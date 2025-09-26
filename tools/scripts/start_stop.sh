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
BASE=/opt/client-lge-gcp-looker/

TODAY=$(date +%Y%m%d)

# THIS directory is your logs, pid file, etc
TMPDIR=/tmp

sleep 5

# well-known Data Source ID - our own internal unique ID
regex_proc="^(aaa|bing|brightcove|edge|googlesearch|sprinklr)$"

if [[ "${PROCNAME}" =~ $regex_proc ]]; then
  echo "Matched process name"
else
  echo "Unknown process"
  exit 1
fi

SCRIPT_BASE="${BASE}/datasources/$PROCNAME/"

PID=$TMPDIR/${PROCNAME}-${THISENV}.pid
LOG=$TMPDIR/${PROCNAME}-${THISENV}-${TODAY}.log
ERROR=$TMPDIR/${PROCNAME}-error.log

echo "LOGGGING TO LOG FILE:"
echo $LOG

PYSCRIPT="${BASE}/${PROCNAME}.py"

CMD="/usr/bin/python3 ${PYSCRIPT} -e ${THISENV}"

COMMAND="$CMD "

USR=user

status() {
    echo
    echo "==== Status"

    if [ -f $PID ]
    then
        echo
        echo "Pid file: $( cat $PID ) [$PID]"
        echo
        ps -ef | grep -v grep | grep $( cat $PID )
    else
        echo
        echo "No Pid file"
    fi
}

start() {
    if [ -f $PID ]
    then
        echo
        echo "Already started. PID: [$( cat $PID )]"
    else
        echo "==== Start"
        touch $PID
        nohup $COMMAND >>$LOG 2>&1 &
        ppid=$!
        sleep 1
        if ps --pid $ppid>>/dev/null
        then echo $ppid >$PID
             echo "Done."
             echo "$(date '+%Y-%m-%d %X'): START" >>$LOG
        else echo "Error... "
             /bin/rm $PID
        fi
    fi
}

kill_cmd() {
    SIGNAL=""; MSG="Killing "
    while true
    do
        LIST=`ps -ef | grep -v grep | grep $CMD | grep -w $USR | awk '{print $2}'`
        if [ "$LIST" ]
        then
            echo; echo "$MSG $LIST" ; echo
            echo $LIST | xargs kill $SIGNAL
            sleep 2
            SIGNAL="-9" ; MSG="Killing $SIGNAL"
            if [ -f $PID ]
            then
                /bin/rm $PID
            fi
        else
           echo; echo "All killed..." ; echo
           break
        fi
    done
}

stop() {
    echo "==== Stop"

    if [ -f $PID ]
    then
        if kill $( cat $PID )
        then echo "Done."
             echo "$(date '+%Y-%m-%d %X'): STOP" >>$LOG
        fi
        /bin/rm $PID
        kill_cmd
    else
        echo "No pid file. Already stopped?"
    fi
}

case "$1" in
    'start')
            start
            ;;
    'stop')
            stop
            ;;
    'restart')
            stop ; echo "Sleeping..."; sleep 1 ;
            start
            ;;
    'status')
            status
            ;;
    *)
            echo
            echo "Usage: $0 { start | stop | restart | status }"
            echo
            exit 1
            ;;
esac

exit 0
