
import http.client, urllib, base64, json, sys
import os
from google.cloud import secretmanager
import google_crc32c


class GCPAuth(Exception):
    def __init__(self):
        self.msg = "auth error"

    # read the oauth secrets and account ID from a configuration file
    def loadSecret(self, x_cred_file):
        # read the s3 creds from json file
        is_success = 0
        creds = {'dummy': 1}

        try:
            credsFile = open(x_cred_file)
            creds = json.load(credsFile)
            is_success = 1

        except Exception as e:
            print(f'Error loading oauth secret from local file called {x_cred_file}')
            sys.exit("System error: " + str(e))

        clean_creds = {'AAAAAA': 'dummy_value'}

        # assume each json key is for a GCP secret
        for x_key in creds:
            secret_id = creds[x_key]
            if secret_id.startswith('GCP_'):
                this_secret = self.getCloudSecret(os.environ['GCP_PROJECT_ID'], secret_id)
                clean_creds[x_key] = this_secret
            else:
                clean_creds[x_key] = secret_id

        return clean_creds

    # get clould secret value
    def getCloudSecret(self, projectId, secretId):
        tempCreds = {'dummy': 1}

        # Create the Secret Manager client.
        client = secretmanager.SecretManagerServiceClient()

        projectId = projectId.replace('{GCP_ENV}',os.environ['GCP_PROJECT_ID'])
        
        # Build the resource name of the secret version.
        name = f"projects/" + projectId + "/secrets/" + secretId + "/versions/latest"

        # Access the secret version.
        response = client.access_secret_version(request={"name": name})

        # print(response)

        # Extract secret values
        cloudSecret = response.payload.data.decode("UTF-8")
        # print("Data: {}".format(cloudSecret))

        return cloudSecret

    # update clould secret
    def addSecretVersion(self, project_id, secret_id, payload):

        project_id = project_id.replace('{GCP_ENV}',os.environ['GCP_PROJECT_ID'])

        # Create the Secret Manager client.
        client = secretmanager.SecretManagerServiceClient()

        # Build the resource name of the parent secret.
        parent = client.secret_path(project_id, secret_id)

        # Convert the string payload into a bytes. This step can be omitted if you
        # pass in bytes instead of a str for the payload argument.
        payload = payload.encode("UTF-8")

        # Calculate payload checksum. Passing a checksum in add-version request
        # is optional.
        crc32c = google_crc32c.Checksum()
        crc32c.update(payload)

        # Add the secret version.
        response = client.add_secret_version(
            request={
                "parent": parent,
                "payload": {"data": payload, "data_crc32c": int(crc32c.hexdigest(), 16)},
            }
        )

        # Print the new secret version name.
        print("Added secret version: {}".format(response.name))




