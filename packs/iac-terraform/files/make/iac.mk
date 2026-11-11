TF_DIR := infra/terraform/@@CLOUD@@
.PHONY: tf-fmt tf-validate tf-plan@@IF frontend@@ publish-web@@ENDIF_INLINE@@
tf-fmt:
	terraform -chdir=$(TF_DIR) fmt -recursive
tf-validate:  ## offline: no backend, no credentials
	terraform -chdir=$(TF_DIR) fmt -check -recursive
	terraform -chdir=$(TF_DIR) init -backend=false -input=false >/dev/null
	terraform -chdir=$(TF_DIR) validate
tf-plan:  ## needs credentials + configured backend
	terraform -chdir=$(TF_DIR) init -input=false
	terraform -chdir=$(TF_DIR) plan -input=false -var-file=terraform.tfvars
@@IF frontend@@
# HTML is no-cache so a publish shows up at once; _next/static/* is content-hashed and cached by the CDN.
publish-web: build-web  ## upload web/out/ to the site bucket (outward-facing: Claude Code asks)
@@IF cloud=aws@@
	B=$$(terraform -chdir=$(TF_DIR) output -raw web_bucket) && \
	aws s3 sync web/out "s3://$$B" --delete --exclude "*.html" && \
	aws s3 sync web/out "s3://$$B" --delete --exclude "*" --include "*.html" --cache-control no-cache
@@ENDIF@@
@@IF cloud=gcp@@
	B=$$(terraform -chdir=$(TF_DIR) output -raw web_bucket) && \
	gcloud storage rsync web/out "gs://$$B" --recursive --delete-unmatched-destination-objects && \
	gcloud storage objects update "gs://$$B/**.html" --cache-control=no-cache
@@ENDIF@@
@@IF cloud=azure@@
	A=$$(terraform -chdir=$(TF_DIR) output -raw web_storage_account) && \
	az storage blob sync --auth-mode login --account-name "$$A" -c '$$web' -s web/out --delete-destination true && \
	az storage blob upload-batch --auth-mode login --account-name "$$A" -d '$$web' -s web/out --pattern '*.html' --content-cache-control no-cache --overwrite
@@ENDIF@@
@@ENDIF@@
