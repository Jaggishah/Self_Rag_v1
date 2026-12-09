# Release Process
Releases go out every Tuesday and Thursday.
1. Create a release branch `release/YYYY-MM-DD` from main.
2. Run the `release-candidate` GitHub Action.
3. QA signs off in #release-qa.
4. Tag the release `vX.Y.Z` and run the `deploy-prod` workflow.
5. Monitor dashboards for 30 minutes. Roll back with the `rollback` workflow if error rate exceeds 2%.
If CI is broken, post in #eng-ci and page the platform on-call.
