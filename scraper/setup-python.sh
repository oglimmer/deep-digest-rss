#!/bin/bash

set -eu

virtualenv --python="${PYTHON:-python3.12}" ./
source ./bin/activate

pip3 install -r requirements.txt
