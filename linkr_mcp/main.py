import argparse
from io import BytesIO
import logging
import os
from mcp.server.fastmcp import FastMCP
from PIL import Image, UnidentifiedImageError
from linkr_mcp.lib.client import LinkrClientError, get_snapshot_bytes
from linkr_mcp.tools.ask_vl import register_ask_vl_tool
from linkr_mcp.config import LINKR_HOST
from linkr_mcp.tools.batch_events import register_batch_events_tool
from linkr_mcp.tools.delay import register_delay_tool
from linkr_mcp.tools.find_text_pos import register_find_text_pos_tool
from linkr_mcp.tools.keyboard import register_keyboard_tool
from linkr_mcp.tools.mouse_abs import register_mouse_abs_tool
from linkr_mcp.tools.mouse_rel import register_mouse_rel_tool
from linkr_mcp.tools.ocr_area import register_ocr_area_tool
from linkr_mcp.tools.snapshot import register_snapshot_tool
from linkr_mcp.tools.snapshot_area import register_snapshot_area_tool
from linkr_mcp.tools.text import register_text_tool
from linkr_mcp.tools.wait_text_appear import register_wait_text_appear_tool


logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
logger = logging.getLogger("linkr-kvm")


def _build_arg_parser() -> argparse.ArgumentParser:
	parser = argparse.ArgumentParser(description="Radxa Linkr KVM MCP server")
	parser.add_argument(
		"--transport",
		choices=("stdio", "sse", "streamable-http"),
		default=os.getenv("MCP_TRANSPORT", "stdio"),
		help="MCP transport mode",
	)
	parser.add_argument("--http", action="store_true", help="Shortcut for --transport streamable-http")
	parser.add_argument("--host", default=os.getenv("MCP_HOST", "127.0.0.1"), help="HTTP/SSE bind host")
	parser.add_argument("--port", type=int, default=int(os.getenv("MCP_PORT", "8000")), help="HTTP/SSE bind port")
	parser.add_argument("--path", default=os.getenv("MCP_PATH", "/mcp"), help="Streamable HTTP mount path")
	parser.add_argument("--sse-path", default=os.getenv("MCP_SSE_PATH", "/sse"), help="SSE endpoint path")
	parser.add_argument(
		"--message-path",
		default=os.getenv("MCP_MESSAGE_PATH", "/messages/"),
		help="SSE message endpoint path",
	)
	return parser

def main():
	args = _build_arg_parser().parse_args()
	try:
		snapshot = get_snapshot_bytes()
		with Image.open(BytesIO(snapshot)) as image:
			logger.info("Linkr snapshot resolution: %sx%s", image.width, image.height)
	except LinkrClientError as error:
		logger.error("Linkr snapshot API check failed: %s", error)
		raise SystemExit(1) from error
	except UnidentifiedImageError as error:
		logger.error("Linkr snapshot API returned an invalid image")
		raise SystemExit(1) from error
	transport = "streamable-http" if args.http else args.transport
	mcp = FastMCP(
		"linkr-kvm",
		host=args.host,
		port=args.port,
		sse_path=args.sse_path,
		message_path=args.message_path,
		streamable_http_path=args.path,
	)
	register_snapshot_tool(mcp)
	register_snapshot_area_tool(mcp)
	register_batch_events_tool(mcp)
	register_keyboard_tool(mcp)
	register_mouse_abs_tool(mcp)
	register_mouse_rel_tool(mcp)
	register_text_tool(mcp)
	register_delay_tool(mcp)
	register_ask_vl_tool(mcp)
	register_ocr_area_tool(mcp)
	register_find_text_pos_tool(mcp)
	register_wait_text_appear_tool(mcp)
	logger.info("Starting Linkr KVM MCP server")
	logger.info("Transport: %s", transport)
	if transport == "streamable-http":
		logger.info("HTTP URL: http://%s:%s%s", args.host, args.port, args.path)
	if transport == "sse":
		logger.info("SSE URL: http://%s:%s%s", args.host, args.port, args.sse_path)
	logger.info("Linkr host: %s", LINKR_HOST)
	logger.info("Waiting for MCP client messages...")
	try:
		mcp.run(transport=transport)
	except KeyboardInterrupt:
		logger.info("Linkr KVM MCP server stopped")
