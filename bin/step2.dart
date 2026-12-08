// Step 2 — one tool.
//
// A tool is a name, a sentence describing it, and a handler. The sentence is
// not documentation: it is what a model reads to decide whether to call this
// tool at all, so it is worth more care than the code under it.
import 'dart:io';

import 'package:mcp_server/mcp_server.dart';

void main(List<String> args) async {
  // Relative paths below are the server folder's, wherever the server is started from.
  Directory.current = File.fromUri(Platform.script).parent.parent;
  const config = McpServerConfig(
    name: 'Course',
    version: '1.0.1',
    capabilities: ServerCapabilities(tools: ToolsCapability(listChanged: true)),
  );
  final server = McpServer.createServer(config);

  server.addTool(
    name: 'desk.count',
    description: 'How many people are waiting at the desk right now',
    inputSchema: const {'type': 'object', 'properties': {}},
    handler: (args) async =>
        CallToolResult(content: [TextContent(text: '{"waiting":3}')]),
  );

  final transport = McpServer.createStdioTransport().get();
  server.connect(transport);
  stderr.writeln('course step2: up, 1 tool');
  // A stdio server lives as long as its client: when the client closes
  // the connection, the process ends with it.
  await transport.onClose;
  exit(0);
}
