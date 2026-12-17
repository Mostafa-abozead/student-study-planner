# Estimated AWS cost analysis (documentation estimate)

**Region:** `us-east-1` (the only region evidenced in captures; permitted lab regions are `us-east-1` and `us-west-2`).
**Status:** Estimate only — **not** an AWS bill, learner-lab charge report, account charge statement, or exported Pricing Calculator estimate. No billing/Cost Explorer access, current credit balance, account-specific discount/credit, or Pricing Calculator export is available in the repository; none is claimed.
**Review date:** 2026-12-17 (Stage 3 AWS cost documentation finalization; existing verified public pricing references reviewed 2026-12-17 were used; no new network/AWS lookup was performed).
**Evidence basis:** Point-in-time captures dated 2026-12-16 where recorded in `submission/milestone-c/evidence/`. Captured quantities are raised as observed historical inputs, not as verified live inventory.

## Value classification

- **Measured / observed:** quantities and captured states shown in existing screenshots/fixtures (instance type/region, three gp3 volumes totaling 48 GiB, one 20 GiB snapshot, one S3 key with two versions totaling 214 B). These are point-in-time observations.
- **Assumed:** billing period hours (730 h full-month; 160 h short session scenario), public list prices, no surplus CPU credits, no paid add-ons, no Elastic IP allocation, no account discounts/credits, no taxes, and a 5 GiB S3 budget placeholder used only in the budget scenario.
- **Estimated:** calculated monthly USD amounts from assumed rates × observed/assumed quantities. All totals are estimates, not actual charges.

## Observed inventory used for quantities

| Resource | Observed quantity / state (point-in-time) | Evidence |
|---|---|---|
| EC2 instance | 1 × `t3.small`, running, `us-east-1a`; AMI ID captured separately | `MC-R1-01`, `MC-R1-02`, `MC-R1-04`, `MC-R8-01` |
| Public IPv4 | 1 public address associated with the instance; address is dynamic after stop/start (addresses intentionally not repeated here) | `MC-R1-01`, `MC-R1-02`, `MC-R8-01` |
| EBS gp3 volumes | 3 volumes: 8 GiB root + 20 GiB data (`vol-026424a47d8678b69`) + 20 GiB restore-test (`vol-09af7c0a174d357f0`) = **48 GiB** | `MC-R4-01`, `MC-R4-03`, `MC-R8-05` |
| EBS snapshot | 1 completed 20 GiB standard snapshot (`snap-055ff8d0859a2e24e`) from the 20 GiB data volume | `MC-R4-02`, `MC-R8-06` |
| S3 Standard | Versioning enabled; Block Public Access all four settings on; one key `tasks/1/attachment` with two versions totaling approximately **214 bytes** (124 B current + 90 B previous) | `MC-R5-02`, `MC-R5-03`, `MC-R5-05`–`MC-R5-07`, `MC-R8-07`–`MC-R8-09` |
| CloudWatch | Basic captured `CPUUtilization` charts; no alarms configured in evidence | `MC-R8-02` |
| Elastic IP | None evidenced in captures; current allocation status requires read-only confirmation | Evidence review; `MC-R1-01` shows a dynamic public IPv4, not an Elastic IP |
| NAT Gateway / load balancer / Route 53 / managed database | None evidenced/not deployed | Architecture diagram; evidence review |

## Assumptions, units, and monthly calculation

The table uses public list-price assumptions for `us-east-1` in USD. Units are stated per line; monthly estimates use 730 hours/month for the full-month scenario. Line items are rounded to cents for display and then summed; unrounded arithmetic differs by at most $0.01.

| Cost line | Classification | Quantity / assumption | Unit rate and source basis | Monthly estimate (USD) |
|---|---|---|---|---:|
| EC2 `t3.small` — full-month scenario | Estimate (observed type × assumed runtime) | 1 instance × 730 running hours | $0.0209/hour (AWS T3 page, Linux/Unix, `us-east-1`) | 730 × $0.0209 = ~$15.26 |
| EBS gp3 — full inventory | Estimate (observed volumes × list rate) | 48 GiB provisioned (8 root + 20 data + 20 restore-test) | ~$0.08/GB-month (AWS EBS pricing example; baseline 3,000 IOPS/125 MiB/s included) | 48 × $0.08 = ~$3.84 |
| EBS snapshot | Estimate (observed snapshot size × list rate) | 20 GiB standard snapshot storage | ~$0.05/GB-month (AWS standard-snapshot pricing example; actual stored/incremental blocks can differ) | 20 × $0.05 = ~$1.00 |
| S3 Standard storage — actual captured data | Measured bytes × list planning rate | ~214 B = ~0.000000199 GiB across two versions | ~$0.023/GB-month planning rate (confirm in Pricing Calculator for exact tier/configuration) | 214 B < $0.01 (rounded $0.00) |
| S3 Standard storage — budget placeholder | Assumption only | 5 GiB budget placeholder (not measured usage) | ~$0.023/GB-month planning rate | 5 × $0.023 = ~$0.12 |
| Public IPv4 | Estimate (observed address × assumed hours) | 1 in-use public address × 730 hours | $0.005/hour (AWS VPC pricing page) | 730 × $0.005 = ~$3.65 |
| S3 requests and data transfer | Unmeasured / excluded from total | Request count and outbound bytes not recorded in evidence | S3 request and transfer pricing varies by class/volume | Excluded (unknown; could add small ongoing charges) |
| Elastic IP / NAT / load balancer / Route 53 / managed DB | Assumed absent (not evidenced) | 0 evidenced | If allocated later, each can add separate charges | $0.00 in evidenced state; verify live |
| **Approximate total — full-month with 5 GiB S3 budget** | Estimate | Full-month running instance, 48 GiB gp3, 20 GiB snapshot, 5 GiB S3 placeholder, one public IPv4 | — | **~$23.87** (displayed rounded line sum; unrounded ~$23.86) |
| **Approximate total — full-month with actual captured S3 bytes** | Estimate | Same but S3 storage computed from 214 B only | — | **~$23.75** |

**Shorter-runtime scenario (estimated):** if the instance runs only during 40 lab sessions × 4 hours = 160 hours, EC2 is about 160 × $0.0209 ≈ **$3.34** and public IPv4 about 160 × $0.005 ≈ **$0.80**; the EBS gp3 ($3.84), snapshot ($1.00), and S3 lines continue to accrue monthly. Estimated total with the 5 GiB S3 placeholder ≈ **$9.10** (≈ **$8.98** using actual captured S3 bytes), plus any data-transfer/request charges. Actual runtime is not recorded in the evidence; choose the scenario that matches the demonstration period. Stopping the EC2 instance stops instance-hour billing but does not stop EBS provisioned-capacity or snapshot billing; verify any public IPv4/EIP billing treatment in the Learner Lab dashboard.

**Effect of restore-test volume:** removing the 20 GiB restore-test volume after recovery validation is approved would reduce EBS provisioned cost by about 20 × $0.08 ≈ **$1.60/month** (before any snapshot changes). Do not remove it without owner approval and evidence preservation.

**Comparison with Milestone A proposal:** the historical proposal estimated 28 GiB total EBS (8 root + 20 data) and about $22.19/month. The observed inventory shows an additional 20 GiB restore-test volume, adding about 20 GiB of gp3 cost. The proposal did not include the restore-test volume because it was created during recovery testing.

## Pricing caveats and verification

- Prices vary by Region, purchase option, runtime, storage class, request pattern, and AWS account terms; `us-east-1` is assumed because it is the only evidenced Region.
- AWS's T3 product page displays `t3.small` at $0.0209/hour for Linux/Unix in US East (N. Virginia). AWS's EBS page gives example rates of $0.08/GB-month for gp3 and $0.05/GB-month for EBS Snapshots Standard; AWS's VPC page lists $0.005/hour for an in-use public IPv4 address. These are public-list assumptions, not a quotation for this learner account.
- The AWS S3 page confirms storage, request, retrieval, and transfer are separate cost dimensions. The $0.023/GB-month S3 Standard figure remains a planning rate pending confirmation in the calculator's current Region/configuration table.
- The AWS Pricing Calculator is an estimator, not a bill. A calculator export was not generated/attached; exact request/transfer usage, discounts, credits, taxes, and actual runtime are unknown. The owner's 2026-12-17 confirmation of successful AWS test execution does not supply account charges or billing data.
- AWS Academy Learner Lab credit, session limits (up to 4 hours), and automatic stopping of instances at session end affect actual spend; monitor the Learner Lab credit dashboard because Billing/Cost Explorer pages may be restricted.
- Record the date, inputs, and exported calculator estimate before using these figures as a final quote. All totals above remain estimates, not actual charges.

## Potential hidden or easy-to-miss charges

- **Public IPv4 / Elastic IP:** public IPv4 addresses and idle Elastic IPs can be chargeable; the instance's public IPv4 is dynamic after stop/start, so do not allocate an Elastic IP without approval. Verify any existing Elastic IP allocations before assuming none.
- **Data transfer out:** outbound HTTP responses, attachment downloads from S3/presigned URLs, and cross-region traffic may incur charges beyond free allowances.
- **EBS details:** provisioned gp3 capacity continues while the instance is stopped; volumes left attached after recovery tests, extra IOPS/throughput above gp3 baseline, orphaned volumes after termination, and snapshot incremental storage can add cost.
- **T3 Unlimited CPU credits:** sustained CPU above the earned-credit baseline may incur additional CPU-credit charges (the AWS T3 page lists $0.05 per vCPU-hour for surplus Linux/RHEL/SLES credits). This estimate assumes no surplus-credit charge.
- **Snapshots:** incremental snapshot billing depends on changed blocks and retention; archive-tier or copied snapshots have different pricing/restore caveats. Additional snapshots or orphaned snapshots are not included.
- **S3 requests, versions, and delete markers:** PUT/GET/LIST/DELETE requests, version accumulation (the app never deletes old versions), incomplete multipart uploads, delete markers, and lifecycle/storage-class transitions can add small but ongoing charges. Deleting a task deletes metadata only; S3 object versions remain until a separately authorized lifecycle or cleanup.
- **CloudWatch:** default basic metrics shown in captures are not the same as custom metrics, detailed monitoring, alarms, dashboards, or log ingestion/retention, which can be chargeable.
- **Services avoided but worth naming:** NAT Gateway, load balancers, Route 53 hosted zones, and managed databases are not evidenced as deployed; if added later they would introduce significant charges.
- **Taxes/currency:** exclude taxes, currency conversion, and account-specific discounts.

## Public AWS pricing sources (existing verified references reviewed 2026-12-17)

Pricing references were reviewed on 2026-12-17 during existing documentation work and reused for this Stage 3 audit; they were not re-fetched over the network in Stage 3.

- [Amazon EC2 T3 instances](https://aws.amazon.com/ec2/instance-types/t3/) — T3 instance table and Linux/Unix `us-east-1` pricing; `t3.small` displayed at $0.0209/hour. T3 Unlimited credit pricing is also noted.
- [Amazon EBS pricing](https://aws.amazon.com/ebs/pricing/) — gp3 provisioned capacity/baseline and standard snapshot pricing examples.
- [Amazon VPC pricing](https://aws.amazon.com/vpc/pricing/) — in-use public IPv4 at $0.005 per address-hour.
- [Amazon S3 pricing](https://aws.amazon.com/s3/pricing/) — storage, request, retrieval, and data-transfer cost dimensions; exact S3 rate must be checked in the calculator for the final estimate.
- [AWS Pricing Calculator](https://calculator.aws/) — intended for a configuration-specific estimate; no export/account charges available here.
