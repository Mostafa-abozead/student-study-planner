# Estimated AWS cost analysis (documentation estimate)

**Region:** `us-east-1` (the only region evidenced in captures; permitted lab regions are `us-east-1` and `us-west-2`).
**Status:** Estimate only — **not** an AWS bill, learner-lab charge report, or exported Pricing Calculator estimate. On 2026-12-17, public AWS pricing pages were reviewed. The T3 rate was corrected to the displayed Linux/Unix `us-east-1` T3 price; EBS gp3/snapshot and public IPv4 rates are supported by AWS pricing examples/pages. S3 Standard is retained as a planning rate and should be confirmed in the Pricing Calculator for the chosen configuration. No billing/Cost Explorer access or account-specific discount/credit was available. All totals remain estimates, not actual charges.

## Observed inventory used for quantities

| Resource | Observed quantity / state | Evidence |
|---|---|---|
| EC2 instance | 1 × `t3.small`, running, `us-east-1a`; monthly runtime assumption below | `MC-R1-01`, `MC-R1-02`, `MC-R8-01` |
| Public IPv4 | 1 public address associated with the instance; address is dynamic after stop/start (addresses intentionally not repeated here) | `MC-R1-01`, `MC-R1-02`, `MC-R8-01` |
| EBS gp3 volumes | 3 volumes: 8 GiB root + 20 GiB data + 20 GiB restore-test = **48 GiB** | `MC-R4-01`, `MC-R4-03`, `MC-R8-05` |
| EBS snapshot | 1 completed 20 GiB snapshot | `MC-R4-02`, `MC-R8-06` |
| S3 bucket | Versioning enabled; Block Public Access all on; one key with two versions totaling approximately 214 bytes (124 B current + 90 B previous) | `MC-R5-02`, `MC-R5-03`, `MC-R5-05`–`MC-R5-07`, `MC-R8-07`–`MC-R8-09` |
| CloudWatch | Basic captured CPUUtilization charts; no alarms configured in evidence | `MC-R8-02` |
| NAT Gateway / load balancer / Route 53 | None evidenced/not deployed | Architecture diagram; evidence review |

## Assumptions and unit-price placeholders

The table uses public list-price assumptions for `us-east-1`. The T3 on-demand price has been updated from the prior archived assumption. EBS and public IPv4 rates were checked against AWS pricing pages; the S3 storage rate remains a planning estimate pending a configuration-specific calculator check.

| Cost line | Assumption | Provisional unit rate | Monthly estimate (USD) |
|---|---|---|---:|
| EC2 `t3.small` — full-month scenario | 730 running hours/month | $0.0209/hour (AWS T3 page, Linux/Unix, us-east-1) | ~$15.26 |
| EBS gp3 — full inventory | 48 GiB provisioned (8 + 20 + 20) | ~$0.08/GB-month (AWS example rate; baseline 3,000 IOPS/125 MiB/s included) | ~$3.84 |
| EBS snapshot | 20 GiB standard snapshot storage | ~$0.05/GB-month (AWS standard-snapshot example; actual stored/incremental blocks can differ) | ~$1.00 |
| S3 Standard storage | Actual captured data is ~214 B (<$0.01 rounded); table keeps a 5 GiB budget placeholder | ~$0.023/GB-month planning rate; confirm in Calculator for exact configuration | $0.00 actual; ~$0.12 at 5 GiB |
| Public IPv4 | 1 in-use address for 730 hours | $0.005/hour (AWS VPC pricing page) | ~$3.65 |
| **Approximate total** | Full-month running instance, 48 GiB gp3, 20 GiB snapshot, 5 GiB S3 budget, one public IPv4 | — | **~$23.87** (with captured S3 bytes, ~$23.75) |

**Shorter-runtime scenario (estimated):** if the instance runs only during 40 lab sessions × 4 hours = 160 hours, EC2 is about 160 × $0.0209 ≈ **$3.34** and public IPv4 about 160 × $0.005 ≈ **$0.80**; storage/snapshot/S3 lines continue to accrue monthly. Estimated total ≈ **$9.10** plus any data-transfer/request charges. Actual runtime is not recorded in the evidence; choose the scenario that matches the demonstration period.

**Effect of restore-test volume:** removing the 20 GiB restore-test volume after recovery validation is approved would reduce EBS provisioned cost by about 20 × $0.08 ≈ **$1.60/month** (before any snapshot changes). Do not remove it without owner approval and evidence preservation.

**Comparison with Milestone A proposal:** the proposal estimated 28 GiB total EBS (8 root + 20 data) and about $22.19/month. The actual inventory shows an additional 20 GiB restore-test volume, adding about 20 GiB of gp3 cost. The proposal did not include the restore-test volume because it was created during recovery testing.

## Pricing caveats

- Prices vary by Region, purchase option, runtime, storage class, request pattern, and AWS account terms; `us-east-1` is assumed.
- AWS's T3 product page displays `t3.small` at $0.0209/hour for Linux/Unix in US East (N. Virginia). AWS's EBS page gives example rates of $0.08/GB-month for gp3 and $0.05/GB-month for EBS Snapshots Standard; AWS's VPC page lists $0.005/hour for an in-use public IPv4 address. These are public-list assumptions, not a quotation for this learner account.
- The AWS S3 page confirms storage, request, retrieval, and transfer are separate cost dimensions. The $0.023/GB-month S3 Standard figure remains a planning rate pending confirmation in the calculator's current Region/configuration table.
- The AWS Pricing Calculator is an estimator, not a bill. A calculator export was not generated in this review; exact request/transfer usage, discounts, credits, taxes, and actual runtime are unknown.
- AWS Academy Learner Lab credit, session limits (up to 4 hours), and automatic stopping of instances at session end affect actual spend; monitor the Learner Lab credit dashboard because Billing/Cost Explorer pages may be restricted.
- Record the date, inputs, and exported calculator estimate before using these figures as a final quote.

## Potential hidden or easy-to-miss charges

- **Public IPv4 / Elastic IP:** public IPv4 addresses and idle Elastic IPs can be chargeable; the instance's public IP changes after stop/start, so do not allocate an Elastic IP without approval.
- **Data transfer out:** outbound HTTP responses, attachment downloads from S3/presigned URLs, and cross-region traffic may incur charges beyond free allowances.
- **EBS details:** provisioned gp3 capacity continues while the instance is stopped; volumes left attached after recovery tests, extra IOPS/throughput above gp3 baseline, and snapshot incremental storage can add cost.
- **T3 Unlimited CPU credits:** sustained CPU above the earned-credit baseline may incur additional CPU-credit charges (the AWS T3 page lists $0.05 per vCPU-hour for surplus Linux/RHEL/SLES credits). This estimate assumes no surplus-credit charge.
- **Snapshots:** incremental snapshot billing depends on changed blocks and retention; archive-tier or copied snapshots have different pricing/restore caveats.
- **S3 requests and versions:** PUT/GET/LIST requests, version accumulation (the app never deletes old versions), incomplete multipart uploads, and lifecycle/storage-class transitions can add small but ongoing charges.
- **CloudWatch:** default basic metrics shown in captures are not the same as custom metrics, detailed monitoring, alarms, dashboards, or log ingestion/retention, which can be chargeable.
- **Services avoided but worth naming:** NAT Gateway, load balancers, Route 53 hosted zones, and managed databases are not deployed; if added later they would introduce significant charges.
- **Taxes/currency:** exclude taxes, currency conversion, and account-specific discounts.

## Public AWS pricing sources checked (2026-12-17)

- [Amazon EC2 T3 instances](https://aws.amazon.com/ec2/instance-types/t3/) — T3 instance table and Linux/Unix `us-east-1` pricing; `t3.small` displayed at $0.0209/hour. T3 Unlimited credit pricing is also noted.
- [Amazon EBS pricing](https://aws.amazon.com/ebs/pricing/) — gp3 provisioned capacity/baseline and standard snapshot pricing examples.
- [Amazon VPC pricing](https://aws.amazon.com/vpc/pricing/) — in-use public IPv4 at $0.005 per address-hour.
- [Amazon S3 pricing](https://aws.amazon.com/s3/pricing/) — storage, request, retrieval, and data-transfer cost dimensions; exact S3 rate must be checked in the calculator for the final estimate.
- [AWS Pricing Calculator](https://calculator.aws/) — use to produce a configuration-specific estimate; not used here to claim actual charges.
