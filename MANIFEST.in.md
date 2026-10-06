include src/ui/styles.css
include src/ui/assets/*.png
include src/ui/assets/*.ico
include config/*.yaml
include .env.example
include requirements.txt
include requirements-dev.txt
include requirements-prod.txt
include README.md
include LICENSE

graft docs
graft scripts

prune tests
prune docker
prune data