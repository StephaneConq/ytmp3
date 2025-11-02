# Use environment variable if set, otherwise use default
export GCLOUD_PROJECT="calm-armor-433112-b6"
# from Step 2.2 above:
export REPO="ytmp3"
# the region you chose in Step 2.4:
export REGION="europe"
# Service name in Cloud Run
export SERVICE="ytmp3-back"
# whatever you want to call this image:
export IMAGE="${SERVICE}-image"
# europe-west1-docker.pkg.dev/calm-armor-433112-b6/spotify-to-youtube-music/sty-back
# use the region you chose above here in the URL:
export IMAGE_TAG=europe-west1-docker.pkg.dev/calm-armor-433112-b6/ytmp3/ytmp3-back

# Build the image:
docker build -t $IMAGE_TAG -f ./Dockerfile --platform linux/x86_64 .
# Push it to Artifact Registry:
docker push $IMAGE_TAG

# deploy
gcloud run deploy $SERVICE --image=$IMAGE_TAG --region=europe-west1 --allow-unauthenticated --project=$GCLOUD_PROJECT