
###############################################
# install default packages
###############################################

sudo apt update -y
sudo apt install git -y
sudo apt install wget -y
sudo apt install python3 python3-dev python3-venv  -y

sudo apt-get install -y gnupg software-properties-common curl

sudo apt install zip  -y

# install PIP
wget https://bootstrap.pypa.io/get-pip.py
sudo python3 get-pip.py

pip install google-cloud-storage

pip3 install google_auth_oauthlib

pip3 install python-dotenv
pip3 install google-cloud
pip3 install google-cloud-secret-manager
pip3 install google-api-python-client
pip3 install requests_oauthlib

pip3 install --user --upgrade google-cloud-aiplatform
pip3 install  --user -U google-cloud-storage
pip3 install  --user -U  "google-cloud-bigquery[all]"
pip3 install IPython

###############################################
# install Node.js
###############################################

curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.1/install.sh | bash

export NVM_DIR="$([ -z "${XDG_CONFIG_HOME-}" ] && printf %s "${HOME}/.nvm" || printf %s "${XDG_CONFIG_HOME}/nvm")"
[ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh" # This loads nvm

nvm install stable

sudo apt-get install yarn -y


###############################################
# install Terraform
###############################################

curl -fsSL https://apt.releases.hashicorp.com/gpg | sudo apt-key add -

sudo apt-get install -y gnupg software-properties-common curl

sudo apt-add-repository "deb [arch=amd64] https://apt.releases.hashicorp.com $(lsb_release -cs) main"

sudo apt-get install terraform -y


###############################################
# GCP - GCS buckets, etc
###############################################

echo "GCP_ENV=${GCP_ENV}"
echo "GCP_REGION=${GCP_REGION}"
echo "GCP_PROJECT_ID=${GCP_PROJECT_ID}"

sleep 2

error_count=0

if [[ -z "${GCP_PROJECT_ID}" ]]; then
  echo "GCP_PROJECT_ID is NOT SET, please set GCP project id"
  error_count=error_count+1
fi
if [[ -z "${GCP_REGION}" ]]; then
  echo "$GCP_REGION is NOT SET, please set gcp region"
  error_count=error_count+1
fi

SOURCE=${BASH_SOURCE[0]}
while [ -L "$SOURCE" ]; do # resolve $SOURCE until the file is no longer a symlink
  DIR=$( cd -P "$( dirname "$SOURCE" )" >/dev/null 2>&1 && pwd )
  SOURCE=$(readlink "$SOURCE")
  [[ $SOURCE != /* ]] && SOURCE=$DIR/$SOURCE # if $SOURCE was a relative symlink, we need to resolve it relative to the path where the symlink file was located
done
DIR=$( cd -P "$( dirname "$SOURCE" )" >/dev/null 2>&1 && pwd )

PYTHON=python3
SCRIPT_HOME=$DIR
echo $SCRIPT_HOME

sleep 5

BASENAME='gcp-vm-install-script'
NOWDT=`date +"%Y-%m-%d"`
NOWTS=`date +"%Y-%m-%d %T"`
LOGFILE=/tmp/$BASENAME.$NOWDT.log

print_info () {
  NOWDT=`date +"%Y-%m-%d %T"`
  echo "$NOWDT INFO  $1"
  echo "$NOWDT INFO  $1"  >> $LOGFILE
}

print_help () {
  echo "Usage: $0 GCP_PROJECT_ID ENVIRONMENT"
  echo "    ENVIRONMENT=(DEV|PROD)"
}

main_func () {

  # GCP_REGION
  ENVIRONMENT=$GCP_ENV

  GCP_PROJECT_ID=$GCP_PROJECT_ID

  echo $GCP_PROJECT_ID

  gcloud config set project $GCP_PROJECT_ID

  sleep 3

  mkdir  $PROJECT_HOME/output
  mkdir  $PROJECT_HOME/output/transform
  mkdir  $PROJECT_HOME/output/archive
  mkdir  $PROJECT_HOME/output/archive/01_extracted_data
  mkdir  $PROJECT_HOME/output/archive/02_transformed

  mkdir  $PROJECT_HOME/datasources/bing/output/
  mkdir  $PROJECT_HOME/datasources/brightcove/output/
  mkdir  $PROJECT_HOME/datasources/edge/output/
  mkdir  $PROJECT_HOME/datasources/googlesearch/output/
  mkdir  $PROJECT_HOME/datasources/sprinklr/output/

  mkdir  $PROJECT_HOME/datasources/bing/output/transform/
  mkdir  $PROJECT_HOME/datasources/brightcove/output/transform/
  mkdir  $PROJECT_HOME/datasources/edge/output/transform/
  mkdir  $PROJECT_HOME/datasources/googlesearch/output/transform/
  mkdir  $PROJECT_HOME/datasources/sprinklr/output/transform/

  #############################################
  # Creat local output folders
  #############################################
}

main_func "$@"

print_info "END $BASENAME"


# END
