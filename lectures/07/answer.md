# Lecture 07 — AWS Chat Application: Exercise and Homework

The initial deployment, browser/API verification, Basic,
Implementation, and Gemini deployment/testing for Advanced 1 are complete.
Advanced 1's Bedrock restoration was applied and verified. Advanced 2-1 is
complete; Advanced 2-2 was not started.

## Exercise

### STEP 1 — AWS sign-in and target verification

I used the course-issued AWS account and the `Student` role. AWS IAM Identity
Center (SSO) was configured in `ap-northeast-1`; the application resources were
deployed in `us-east-1`.

- `aws sts get-caller-identity` completed and returned the assigned account identity
- Confirmed that the account is my assigned course account
- Confirmed that the role ARN contains `AWSReservedSSO_Student_`
- Bedrock `converse` test: `ThrottlingException` — Bedrock reported that the daily
  token limit had been reached. This happened on my first test in this environment.

The direct Bedrock test returned a daily-token `ThrottlingException`. I
continued with the exercise's temporary shared-Bedrock fallback rather than
changing the configured role or granting additional permissions.

### STEP 2 — State bucket and frontend

- State bucket setup completed successfully; the S3 bucket and local
  `backend.hcl` were created. The bucket name/account ID are omitted.
- Confirmed that `backend.hcl` was generated locally and ignored by Git
- `npm ci`: completed; 204 packages installed and the audit reported zero
  vulnerabilities.
- `npm run build`: completed successfully with Vite; 1,458 modules transformed.

The state bucket was separate from the website bucket. Its encrypted, versioned
Terraform state supported managing the deployment from a replacement Codespace.
After Terraform destroyed the managed application resources and the state was
empty, the cleanup procedure removed the bucket.

### STEP 3 — Plan review

- `terraform init -backend-config=backend.hcl`: successful; S3 backend initialized.
- `terraform fmt -check`: completed without formatting errors.
- `terraform validate`: successful; the configuration is valid.
- Final plan summary: `Plan: 36 to add, 0 to change, 0 to destroy.`
- Lambda plan review: `simplechat-chat`, Python `3.14`, handler
  `index.lambda_handler`, 128 MB memory, 30-second timeout, Nova Lite model ID,
  and the configured shared-Bedrock role ARN (redacted).
- Reviewed the CloudFront distribution, Cognito pool and user, and Lambda
  function.
- Confirmed the account restriction and `us-east-1` target and checked locally before applying
- Lambda policy review: it granted `bedrock:InvokeModel` and
  `bedrock:InvokeModelWithResponseStream`; the model actions used the configured
  wildcard resource, and `sts:AssumeRole` was limited to the configured shared
  role.

### STEP 4 — Apply

- Final Terraform apply line: `Apply complete! Resources: 36 added, 0 changed, 0 destroyed.`
- CloudFront distribution ID: `E3K2UN529QC3FV`
- CloudFront URL: ----
- Terraform output model ID: `us.amazon.nova-lite-v1:0`
- Lambda function output: `simplechat-chat`
- Deployment region: `us-east-1`
- Resources added, changed, and destroyed: **36, 0, and 0, respectively**

CloudFront deployment completed before I tested the site.

### STEP 5 — Sign-in, API, response, and logs

- Completed Cognito sign-in and set a new password
- A signed-in browser request returned a useful answer
- Unauthenticated API response, first `curl -i` line: `HTTP/2 401`; API Gateway
  returned `UnauthorizedException`.
- ```text
  Using model: us.amazon.nova-lite-v1:0
  Switching to the shared Bedrock role: ---
  Bedrock response: stopReason=max_tokens; inputTokens=12; outputTokens=512; totalTokens=524
  REPORT: Duration=7211.34 ms; Billed Duration=7559 ms; Memory Size=128 MB; Max Memory Used=92 MB; Init Duration=346.87 ms
  ```
- Observed model: `us.amazon.nova-lite-v1:0`
- Bedrock input/output tokens: 12 input, 512 output (524 total).
- Lambda execution: 7,211.34 ms duration, 7,559 ms billed, 128 MB configured
  memory, 92 MB maximum used, and 346.87 ms initialization.
- The signed-in chat returned an answer, but it reached the 512-token output
  limit and was truncated. The unauthenticated request was rejected by API
  Gateway and did not invoke Lambda.

The `401 UnauthorizedException` was consistent with API Gateway rejecting the
unauthenticated request at the Cognito authorizer. The successful signed-in
request reached Lambda and produced the model and execution details shown above.

### Observations and questions

- The web page and static assets were publicly reachable, but the chat API
  required Cognito authentication; the unauthenticated POST returned `401`.
- The direct Bedrock test returned a daily-token `ThrottlingException` on my
  first test in this environment. The course-provided shared-Bedrock fallback
  subsequently worked, but the initial quota error did not establish why the
  account had already reached its daily limit.
- Nova Lite returned a useful explanation, but the response was truncated at
  the configured 512-token maximum. I therefore treated its token count as a
  capped observation, not a typical answer length.
- **Question:** Why did the assigned account report that its daily Bedrock
  token allowance was exhausted on my first direct test? The available error
  message did not identify the underlying quota usage.

## Homework

### Basic

**Progress:** COMPLETE

#### Access and authorization

The CloudFront-hosted page and its static assets were publicly reachable; the
page itself was not a security boundary. Only email addresses configured in
`allowed_emails` were provisioned as Cognito users, and public self-service
sign-up was disabled. A user had to sign in to obtain a Cognito token before
calling the protected `POST /chat` API. API Gateway validated that token before
invoking Lambda. The unauthenticated API check returned `401`; it did not make
the page private. The CORS `OPTIONS` preflight was unauthenticated and was not a
chat invocation.

#### Architecture and Terraform resources

The following mapping was based on the deployed `terraform state list` before
cleanup.

| Architecture role                | Deployed Terraform state addresses                                                                                                                                                                                                                    |
| -------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| CDN and public application entry | `aws_cloudfront_distribution.website`; `aws_cloudfront_origin_access_control.website`; cache and response-header policies are data sources                                                                                                        |
| Static frontend storage          | `aws_s3_bucket.website`, its CORS configuration, bucket policy and public-access block; `aws_s3_object.index_html`, `aws_s3_object.config_js`, and `aws_s3_object.frontend[...]`                                                              |
| Sign-in and identity             | `aws_cognito_user_pool.chatbot`, `aws_cognito_user_pool_client.chatbot`, and `aws_cognito_user.allowed[0]`                                                                                                                                      |
| API entry point                  | `aws_api_gateway_rest_api.chatbot`, `aws_api_gateway_resource.chat`, `aws_api_gateway_authorizer.cognito`, chat method/integration, deployment and `prod` stage; CORS methods, integrations, responses and gateway responses are also present |
| Request handling                 | `aws_lambda_function.chat`, `aws_lambda_permission.api_gateway`, `aws_iam_role.chat_lambda`, `aws_iam_role_policy.chat_lambda_bedrock`, and `aws_iam_role_policy_attachment.chat_lambda_basic`                                              |
| Model answers                    | Lambda called the Amazon Bedrock Converse API. The state included `data.aws_iam_policy_document.chat_lambda_bedrock`; Bedrock itself was not a Terraform-managed model instance                                                                     |
| Logs                             | `aws_cloudwatch_log_group.chat_lambda`; the Lambda basic execution policy attachment permitted log writes                                                                                                                                           |
| Terraform state                  | The encrypted, versioned S3 backend bucket was created separately by the setup script, so it is not an application resource in this state list                                                                                                        |

The state list also included Terraform data sources for the Lambda archive,
caller identity, AWS region, and IAM/CloudFront policy documents. No resource
values, account IDs, or email addresses are included in this mapping.

#### Observed usage and monthly inference estimate

The estimate used the exercise's workload assumption:

`100 users × 10 questions per user per day × 20 days = 20,000 model calls per month.`

For this estimate, I used the token counts from my observed Bedrock `usage` log
entry and the model returned by `terraform output model_id`. I defined:

- `I` = observed average input tokens per call, including any conversation history;
- `O` = observed average output tokens per call;
- `Rin` = the on-demand input price used, in USD per 1 million tokens, for the
  deployed model and AWS region;
- `Rout` = the on-demand output price used, in USD per 1 million tokens, for
  that model and region.

The estimated monthly inference cost was:

`20,000 × ((I / 1,000,000 × Rin) + (O / 1,000,000 × Rout))`

| Input to estimate                | Value and source                                                                                                         |
| -------------------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| Model ID                         | `us.amazon.nova-lite-v1:0`                                                                                             |
| Observed input tokens (`I`)    | 12 for the one logged call; single-sample observation, not a measured average                                            |
| Observed output tokens (`O`)   | 512 for the one logged call; it hit `max_tokens`, so I treated this as a capped response rather than a typical average |
| Input rate (`Rin`)             | $0.06 per 1M tokens ($0.00006 per 1K); on-demand, `us-east-1`                                                          |
| Output rate (`Rout`)           | $0.24 per 1M tokens ($0.00024 per 1K); on-demand, `us-east-1`                                                          |
| Estimated monthly inference cost | $2.472, or approximately **$2.47/month**, using the single observed call as the per-call assumption                |

Calculation: 20,000 calls × 12 input tokens = 240,000 input tokens, costing
0.24M × $0.06 = $0.0144. For output, 20,000 × 512 = 10,240,000 tokens,
costing 10.24M × $0.24 = $2.4576. Total: $0.0144 + $2.4576 = $2.472.
Rates were checked in the [AWS Bedrock Price List for `us-east-1`](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonBedrock/current/us-east-1/index.json),
published 2026-12-11; see also [Amazon Bedrock pricing](https://aws.amazon.com/bedrock/pricing/).

This was an inference-only estimate before free-tier discounts. It assumed
constant average token usage and the stated number of monthly calls. Conversation
history could increase input tokens over time. Lambda, API Gateway, CloudFront,
S3, CloudWatch Logs, data transfer, and the Terraform state bucket could add
charges; they were not included in the formula. I did not verify free-tier
eligibility or treat it as guaranteed.

#### AI use and verification

I used an AI assistant in VS Code/Codespaces to help with this exercise,
including Terraform changes, plan reviews, AWS CLI deployment and cleanup, and
CloudWatch log checks under my configured AWS SSO profile. I approved the
Terraform plans before applying them and completed the browser sign-in and
response checks. I didn't include credentials, the account ID, or the public
app URL in this submission.

### Implementation

**Progress:** COMPLETE

- **Change and reason:** Changed the existing model setting from Nova Lite to
  Nova Micro, then compared cost, latency, and answer quality using the same prompt.
- **Plan/apply:** `Plan: 0 to add, 1 to change, 0 to destroy.` Apply completed:
  `Resources: 0 added, 1 changed, 0 destroyed.`
- **Changed resources:** `aws_lambda_function.chat` was updated in place; the
  `MODEL_ID` environment variable changed from Nova Lite to Nova Micro.
- **Unexpected replacements or deletions:** None shown in the reviewed plan.
- **Same test question:** `hi do you know how to make a loop in python?` was
  submitted in the CloudFront chat for both Nova Lite and Nova Micro.
- **Before:** Nova Lite; 12 input tokens, 512 output tokens, `stopReason: max_tokens`; 7,211.34 ms duration (including 346.87 ms initialization).
- **After:** Nova Micro; 12 input tokens, 512 output tokens, `stopReason: max_tokens`; 4,655.69 ms duration (including 341.77 ms initialization).
- **Result:** Both models produced a useful explanation but both hit the
  512-token output cap, so neither response was complete. In this one
  initialization-bearing sample, Micro's reported duration was 2,555.65 ms
  (about 35.4%) lower; this is not a reliable warm-latency comparison. At the
  same token counts, the published on-demand rates ($0.035 per 1M input tokens and $0.14 per 1M output tokens)
  imply about $1.442/month for Nova Micro versus $2.472/month for Nova Lite
  under the 20,000-call assumption, a difference of about $1.03 (41.7%). These
  are estimates, not measured monthly bills, and the output reached the
  configured token cap.
- **Rollback:** Restored `model_id` to `us.amazon.nova-lite-v1:0`, reviewed the
  one-change/zero-destroy plan, and applied it. Final apply:
  `Resources: 0 added, 1 changed, 0 destroyed.`

I changed one variable at a time, applied only the saved plans I reviewed, and
compared responses to the same question. After recording the result, I restored
`model_id` to Nova Lite, then planned and applied the Basic configuration before
starting Advanced 1.

### Advanced 1 — Switch the LLM endpoint

Gemini deployment verified; Bedrock restoration
applied and verified.

- **Provider and model:** Google Gemini, `gemini-3.5-flash-lite`.
- **Same test question:** `hi do you know how to make a loop in python?` was
  submitted for the Nova Lite, Nova Micro, and Gemini tests.
- **API endpoint:** `https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent`
- **Authentication method:** `x-goog-api-key` request header; never include the key itself.
- **Request conversion:** The implementation mapped Bedrock `messages` content
  to Gemini `contents` and `parts`, and assistant messages to Gemini's `model`
  role. It mapped Bedrock's output-token setting to
  `generationConfig.maxOutputTokens`. The frontend `conversationHistory`
  contract remained unchanged.
- **Response conversion:** The Lambda mapped Gemini's generated text from
  `candidates[0].content.parts[0].text` and token usage from `usageMetadata`
  into the response expected by the frontend.
- **Key handling:** The direct API test read the key from the local
  `GEMINI_API_KEY` environment variable. The key was not printed or added to
  source control. The key was stored in Secrets Manager outside Terraform;
  Terraform read only secret metadata and granted Lambda `GetSecretValue` for
  that secret's ARN. The secret value was never stored in Terraform state.
- **Minimal API request result:** Successful JSON response with
  `finishReason: STOP`; 13 prompt tokens, 92 candidate tokens, 105 total tokens.
  The `curl -s` request did not capture the HTTP status code.
- **Reviewed Lambda deployment plan:** `Plan: 1 to add, 1 to change, 0 to destroy.` It created the narrowly scoped Secrets Manager read policy and
  updated Lambda in place with the Gemini model and secret ARN environment
- **Apply result:** `Apply complete! Resources: 1 added, 1 changed, 0 destroyed.`
  Terraform output reported model ID `gemini-3.5-flash-lite`.
- **Deployed Lambda result:** The authenticated app returned a Gemini answer.
  Logs showed 13 prompt tokens, 394 candidate tokens, 407 total tokens,
  `finishReason: STOP`, 6,880.46 ms duration, 7,221 ms billed duration, 91 MB
  maximum memory used, and 340.40 ms initialization.
- **Observed failure and evidence for cause:** No Gemini API failure was observed.
  Earlier Bedrock account throttling was handled by the course's shared-Bedrock
  fallback and was not a Gemini failure.
- **Fix and verification:** Lambda retrieved the API key from Secrets Manager
  and successfully called Gemini; the browser displayed the answer and the log
  reported Gemini usage.
- **Bedrock restoration:** Reviewed plan: `0 to add, 1 to change, 1 to destroy`,
  with no replacements. It updated `aws_lambda_function.chat` from Gemini to
  `us.amazon.nova-lite-v1:0` and removed only
  `aws_iam_role_policy.chat_lambda_gemini[0]`. Apply completed: `0 added, 1 changed, 1 destroyed`.
  Both `terraform output model_id` and the deployed Lambda `MODEL_ID`
  environment variable reported `us.amazon.nova-lite-v1:0`. The signed-in
  browser returned an answer to the same test prompt. A fresh CloudWatch event
  reported `Using model: us.amazon.nova-lite-v1:0` and the shared-Bedrock
  fallback.

The API key must not be placed in Terraform variables or a
`aws_secretsmanager_secret_version` managed by Terraform, because the secret
value would be stored in Terraform state even if marked sensitive. The exercise
used a Secrets Manager secret created outside Terraform; Terraform managed only
its metadata and a narrowly scoped `secretsmanager:GetSecretValue` permission.
I removed that unmanaged secret after application cleanup.

### Advanced 2 — Blue/Green deployment

Advanced 2-1 is complete: the 10% Nova Micro
canary passed, Green was promoted, Terraform rolled back to Blue, and
out-of-band alias drift was reconciled. Advanced 2-2 remains.

#### 2-1 — Manual switch and rollback

**Acceptance criteria, recorded before deploying Green**

- **Error criterion:** Zero failed requests among the 30 canary invocations.
- **Latency criterion:** Green's warm p50 duration must be no more than 2×
  Blue's warm p50 duration. Exclude invocations with `Init Duration` from both
  samples.
- **Answer-quality criterion:** The response to
  `hi do you know how to make a loop in python?` must be relevant and complete;
  it must not end with `stopReason: max_tokens`.
- **Minimum Green sample:** At least three Green executions were required. The
  batch of 30 yielded five Green executions, so no additional batch was needed.

Cold starts were excluded from the warm latency comparison using `Init Duration`. The 10% canary weight was probabilistic: 30 invocations produced
five Green executions, not a guaranteed three.

**Experiment and observations**

- Green change: Changed only `model_id` from Nova Lite to Nova Micro.
- Blue version: `1`
- Green version: `2`
- Initial alias plan and apply summary: `3 to add, 3 to change, 2 to destroy`; the two replacements were the API Gateway deployment and Lambda
  permission. Apply completed with `3 added, 3 changed, 2 destroyed`.
- Blue verification: The signed-in app returned an answer to the repeated
  Python-loops prompt. A fresh CloudWatch event reported version `1` and
  `Using model: us.amazon.nova-lite-v1:0`.
- Canary alias plan and apply summary: `0 to add, 2 to change, 0 to destroy`,
  with no replacements. It updated the Lambda model and routed the `live`
  alias from Blue version `1` to Green version `2` at 10%. Apply completed
  with `0 added, 2 changed, 0 destroyed`.

| Measurement                                  |                                                          Blue version |                                                                Green version |
| -------------------------------------------- | --------------------------------------------------------------------: | ---------------------------------------------------------------------------: |
| Invocation count / `ExecutedVersion` count |                                                                    25 |                                                                            5 |
| Errors                                       |                                                                     0 |                                                                            0 |
| Warm duration samples or summary             |              24 warm samples; p50 569.73 ms (one cold start excluded) |                      4 warm samples; p50 407.04 ms (one cold start excluded) |
| Model and answer-quality observations        |                  Nova Lite; signed-in browser response was successful | Nova Micro; direct version-2 check returned a relevant, complete explanation |
| Token usage / stop reason, when available    | 12 input, 512 output; `max_tokens` in the earlier Blue browser test |                                           12 input, 495 output; `end_turn` |

- Decision to promote, retain Blue, or repeat the test: **Promote Green version
  `2` to 100%.**
- Reason against the predeclared criteria: **All criteria passed.** The 30
  canary calls had no `FunctionError`; five executed Green, providing at least
  three Green samples. Green's warm p50 (407.04 ms) was below the 2× Blue
  threshold (1,139.46 ms). A direct version-2 test of the required Python-loops
  prompt was complete and ended with `end_turn`, not `max_tokens`.
- Alias switch plan and verification: `0 to add, 1 to change, 0 to destroy`,
  no replacements; applied to set primary version `2` and remove canary
  routing. Alias inspection showed version `2` with no additional weights.
  Thirty post-promotion invocations all returned `ExecutedVersion: 2` with no
  CLI or Lambda function errors.
- Rollback target and measured rollback time: Returned `live` to Blue version
  `1` with a one-alias-change plan (`0 add, 1 change, 0 destroy`). Apply-to-
  verification took 16.21 seconds; AWS confirmed alias version `1`, and a
  subsequent alias invocation executed version `1` with Nova Lite.
- Out-of-band alias update and resulting Terraform drift: Directly changed
  `live` to version `2`. Terraform detected the drift and planned one alias
  update from remote version `2` back to configured version `1`
  (`0 add, 1 change, 0 destroy`; no replacements).
- Reconciliation: Treated Terraform configuration as authoritative, applied
  the reviewed one-alias-change plan, verified `live` returned to version `1`,
  and confirmed the next Terraform plan reported `No changes`.

I used immutable published Lambda versions and routed API Gateway through the
`live` alias. I reviewed each saved plan before applying it. The direct AWS CLI
alias change simulated an emergency, produced detectable Terraform drift, and
was reconciled against the Terraform configuration.

#### 2-2 — AI-assisted deployment with human approval

Prompt used:

```text
Help me deploy the simplechat Lambda with Blue/Green routing through the live
alias. Work in simplechat/terraform and follow section 2-1 of
lectures/07/problem.md.

Green change: [STATE THE ONE CHANGE]
Acceptance criteria: [STATE THE PRE-AGREED ERROR, LATENCY, SAMPLE-SIZE, AND
ANSWER-QUALITY CRITERIA]

Stop and report before applying Green, after measuring the canary, and before
applying a switch or rollback. Wait for my explicit approval at each checkpoint.
Report the plan, then a table of version counts, errors, and latencies with a
justified recommendation. Apply only the plan file I approved. Keep
-auto-approve off. Avoid terraform destroy, state commands, force-unlock, and
AWS settings changes. Edit only terraform.tfvars and the files needed for Green.
Leave account IDs, emails, and tokens out of reports. Stop and ask if anything
differs from expectations.
```

The AI's AWS access is equivalent to my own for the configured credentials. I inspected each proposed command, target, saved plan, raw output, and final
routing myself. I did not approve an apply merely because the AI recommends it.

## Cleanup

- Cleanup status: done (2026-12-13) for the AWS resources; the Codespace
  was stopped, while console verification remained pending.
- Terraform-managed resources, the Gemini secret, and the state bucket were
  removed.
- Terraform destroy plan: reviewed; 37 managed application resources, all
  `delete` actions. The separately managed state bucket and Gemini secret were
  not part of that plan.
- Final Terraform destroy result (the reviewed destroy plan was applied with
  `terraform apply`): `Apply complete! Resources: 0 added, 0 changed, 37 destroyed.`
- Terraform state verification: `terraform state list` returned no resources.
- Final state bucket deletion output (bucket name redacted to omit the account
  ID): `Deleted bucket [REDACTED]`. The script first confirmed the state was
  empty, then reported `Versions: Deleted 37 items.` and
  `DeleteMarkers: Deleted 24 items.`
- AWS CLI verification: Terraform reported 37 application resources destroyed
  and an empty state before bucket deletion; the state bucket is absent,
  `backend.hcl` is removed, the Lambda function is not found, its log group is
  absent, and the Gemini secret is not found. Console verification remains
  pending.
- Gemini secret deleted, force deletion was authorized, and a
  subsequent `describe-secret` returned `ResourceNotFoundException`.
- Codespace stopped.
