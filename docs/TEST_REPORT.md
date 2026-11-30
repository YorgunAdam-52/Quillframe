# Quillframe 2.3.0 — test report
Executed: backend_test.py (HTTP auth, legacy campaign migration, no automatic old bestiary cache, import/rights gate/search/delete, document backups and shutdown); localization_backend.py; core.test.cjs; character_import.test.cjs; studio_physics.test.cjs (648 results); JS syntax and Python compilation.
Live SRD downloads and external HTTPS JSON requests were not verified: sandbox network access unavailable. Open5e API schema and source keys checked against public documentation; exact 2024 dataset revision and completeness not independently verified. Windows desktop integration and full UI workflow not verified. Imported packs are stored separately from campaign backups. Existing campaign data and old cache are not deleted. Source repository does not contain commercial compendium files or hard-coded 5eTools download URLs.


GitHub Actions: [v2.3.0 release build](https://github.com/YorgunAdam-52/Quillframe/actions/runs/46344274795) passed regression tests, Windows portable packaging, packaged backend verification and prerelease publication. Interactive Windows desktop testing is still pending.
