#!/bin/bash

####################################################
# generic START STOP bash script
####################################################

# export ENVIRONMENT=DEV or PROD
# manually set on EC2
. $HOME/.env

if [ $# -lt 2  ]
  then
    echo "Not enough arguments supplied"
    exit 1
fi

# 1st ARG is the process name
TMP_STR=$1
PROCNAME=$(echo $TMP_STR | tr '[:upper:]' '[:lower:]')
TMP_STR=$2
GCP_ENV=$(echo $TMP_STR | tr '[:upper:]' '[:lower:]')

THISENV=$GCP_ENV

echo "PROCNAME=$PROCNAME"
echo "GCP_ENV=$GCP_ENV"

# THIS is your Deployment directory
BASE=$HOME/client-lge-gcp-looker
. $BASE/.env

TODAY=$(date +%Y%m%d)

# THIS directory is your logs, pid file, etc
TMPDIR=/tmp

sleep 5

# well-known Data Source ID - our own internal unique ID
regex_proc="^(aaa|bing|brightcove|edge|googlesearch|sprinklr)"

PROCBASE='aaa'
if [[ "${PROCNAME}" =~ $regex_proc ]]; then
  echo "Matched process name"
  PROCBASE=${BASH_REMATCH[0]}
else
  echo "Unknown process"
  exit 1
fi

SCRIPT_BASE="${BASE}/datasources/$PROCBASE"

PID=$TMPDIR/${PROCNAME}-${THISENV}.pid
LOG=$TMPDIR/${PROCNAME}-${THISENV}-${TODAY}.log
ERROR=$TMPDIR/${PROCNAME}-error.log

echo "LOGGGING TO LOG FILE:"
echo $LOG

PYSCRIPT="${SCRIPT_BASE}/${PROCNAME}.py"

CMD="/usr/bin/python3 ${PYSCRIPT}"

COMMAND="$CMD "

echo "${COMMAND} ${LOG}"

nohup $COMMAND >> $LOG 2>&1 &
