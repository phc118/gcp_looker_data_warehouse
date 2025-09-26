#!/bin/bash

echo "BEGIN: AFTER INSTALL"

sudo apt update -y

python3 -m pip install -U pip --user

. /home/ubuntu/.env

BASE_DIR=/opt/client-lge-gcp-looker
SCRIPT_DIR=${BASE_DIR}/scripts
SS_SCRIPT=${SCRIPT_DIR}/start_stop.sh

pip3 install -r $BASE_DIR/requirements.txt

# GCP_ENV = dev or prod 

if [[ -f $SS_SCRIPT ]]
then
    echo "$SS_SCRIPT exists on your filesystem."
    
    sudo rm -fR $BASE_DIR/*

else
    echo "$SS_SCRIPT does NOT exist on your filesystem."
fi

echo "END: BEFORE INSTALL"
