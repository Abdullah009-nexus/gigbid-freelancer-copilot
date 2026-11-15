# AI usage disclosure

## Tools used

The GigBid MVP was developed with assistance from the OpenAI Copilot coding assistant in VS Code.
The assistant helped draft application code, tests, configuration, CI, and project documentation.
The project owner supplied the assignment plan, selected GigBid as the target, clarified that the
OCR plan was unrelated, and requested a public repository.

## Verification and limitations

The assistant ran the Python test suite, Ruff, dependency checks, the web production build, and the
frontend package audit. It also exercised the local browser flow for browsing a demo job, editing and
saving a proposal, and approving it locally. These checks cover only the current demo MVP; they are
not evidence of live marketplace behavior or assignment-level R&D results.

An early file inspection exposed an important mismatch: a separate OCR migration plan was present,
while the selected project brief described GigBid. The owner clarified that the OCR project must
remain untouched and that a new GigBid project should be built in the current workspace.

The initial GigBid implementation did not include authentication, a real GigSim adapter, external
MCP connections, LangGraph orchestration, RAG, persistent production services, or deployment.
These limitations are documented rather than presented as completed features. No live marketplace
data, hidden test data, reviewer credentials, or API secrets were used or committed.
