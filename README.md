# TriageAgent

A bug-triage agent built with the [Strands Agents SDK](https://strandsagents.com), running on
Amazon Bedrock AgentCore Runtime and using the Amazon Ergo model through Amazon Bedrock.

Given a bug report, the agent searches and reads a small bundled Python repository
(read-only tools) and replies with JSON:

```json
{
  "component": "billing.py invoice total calculation",
  "severity": "medium",
  "suspected_cause": "to_cents() truncates instead of rounding (billing.py:17-18) ...",
  "next_step": "Use Decimal arithmetic and round half up ..."
}
```

Blog post: _link coming soon_

## Layout

| Path | Purpose |
| --- | --- |
| `app/agent/main.py` | AgentCore entrypoint, system prompts, agent construction |
| `app/agent/triage_tools.py` | Read-only tools: `search_repo`, `read_file`, `list_files` |
| `app/agent/model/load.py` | Bedrock model setup (Ergo, `max_tokens=8192`) |
| `app/agent/sample_repo/` | The codebase being triaged |
| `agentcore/` | AgentCore CLI project config and CDK app |

`sample_repo/` is a small test fixture. Its bugs are intentional so the agent has something to find. They
are not defects in this project.

## Prerequisites

- An AWS account with Amazon Bedrock access to Ergo in `us-west-2`
- Node.js 20.12 or later and the AgentCore CLI (`@aws/agentcore`)
- Python 3.10 or later
- AWS credentials configured (for example `export AWS_PROFILE=<your-profile>`)

## Model

Ergo is only reachable through an inference profile, never the bare `amazon.ergo-1.0` ID. `load.py` uses
`global.amazon.ergo-1.0`. Use `us.amazon.ergo-1.0` to keep inference in US Regions. Override the model with
the `MODEL_ID` environment variable.

Ergo reasons before it answers and spends part of the output budget on that reasoning, so keep `max_tokens`
at 8192 or higher.

## Get the code

```bash
git clone https://github.com/RupalBhatt/Ergo-Bugbucket-Triage.git
cd Ergo-Bugbucket-Triage
```

## Run locally

```bash
agentcore dev
```

## Deploy

```bash
export AWS_REGION=us-west-2
agentcore deploy --region us-west-2
```

The first deploy creates `agentcore/aws-targets.json` from your current AWS account and region. That file
and `agentcore/.cli/deployed-state.json` are gitignored because they contain your account ID. See
`agentcore/aws-targets.example.json` for the format.

## Invoke

Use a new session ID for each bug report. The agent keeps conversation history per session, so reusing one
carries the previous report into the next answer.

```bash
agentcore invoke --runtime agent \
  --session-id "demo-$(date +%s)-dddddddddddddddddddddd" \
  --payload '{"prompt":"Bug report: invoice totals are off by a cent for some orders with tax."}'
```

The output is a raw event stream. The JSON answer arrives in many small text chunks.

## Severity rubric

Set `TRIAGE_RUBRIC=1` in the Runtime environment to switch to the system prompt that includes a severity
rubric (for example, money calculated wrongly is `critical`). Without it, the agent chooses severity on its
own.

## Clean up

The deploy creates a CloudFormation stack named `AgentCore-TriageAgent-default`. To remove everything, delete
that stack in the CloudFormation console or with `aws cloudformation delete-stack`.

## License

MIT. See [LICENSE](LICENSE).
