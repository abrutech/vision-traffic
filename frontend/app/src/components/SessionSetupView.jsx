import React, { useState } from "react";

import Button from "@material-ui/core/Button";
import { Card, Row, Form } from "react-bootstrap";
import { css, StyleSheet } from "aphrodite";
import Swal from "sweetalert2";
import TextField from "@material-ui/core/TextField";

import {
  copyFromS3,
  createNewSession,
  getS3FilePaths,
  verifySid,
} from "../services/apiCalls";
import { FLOW_STAGES, SESSION_STATUS } from "../services/constants";
import fireLoadingModal from "./../utilities/fireLoadingModal";

const SessionSetupView = ({ setStage, setSidContext }) => {
  const [email, setEmail] = useState("");
  const [sid, setSid] = useState("");

  const handleVerifySid = (e) => {
    e.preventDefault();
    const form = e.currentTarget;
    if (form.checkValidity()) {
      verifySid(sid).then((result) => {
        console.log("result", result);
        switch (result) {
          case SESSION_STATUS.VERIFIED: {
            Swal.fire({
              icon: "success",
              title: "Your SID is valid!",
              text: `The SID you entered was verified. Proceed to upload videos.`,
            }).then(() => {
              setSidContext(sid);
              setStage(FLOW_STAGES.UPLOAD_STAGE);
            });
            break;
          }
          case SESSION_STATUS.S3_UPLOADED: {
            setSidContext(sid);
            fireLoadingModal({
              title: "Please wait!",
            });
            getS3FilePaths(sid)
              .then((s3FilePaths) => {
                copyFromS3(sid, s3FilePaths, true)
                  .then((result) => {
                    console.log("copy from s3 result:", result);
                    setStage(FLOW_STAGES.COUNTER_CONFIG);
                    Swal.close();
                  })
                  .catch((e) =>
                    console.log("Something went wrong while copying from s3", e)
                  );
              })
              .catch((e) =>
                console.log("error while trying to get the s3 file paths", e)
              )
              .finally(() => Swal.close());
            break;
          }
          case SESSION_STATUS.S3_DOWNLOADED: {
            setSidContext(sid);
            setStage(FLOW_STAGES.COUNTER_CONFIG);
            break;
          }
          case SESSION_STATUS.RUNNING: {
            console.log("moving to see running results");
            setSidContext(sid);
            setStage(FLOW_STAGES.RUNNING);
            break;
          }
          case SESSION_STATUS.DONE: {
            console.log("moving to counter config");
            setSidContext(sid);
            setStage(FLOW_STAGES.DONE);
            break;
          }
          case SESSION_STATUS.COUNTERS_SET: {
            Swal.fire({
              icon: "error",
              title: "Something went wrong!",
              text: `Please contact us at info@abrutech.com`,
            });
            break;
          }

          default:
            Swal.fire({
              icon: "error",
              title: "SID you entered is invalid",
              text: `Unfortunately we were not able to verify the Session ID you entered. Please check the SID`,
            });
            break;
        }
      });
    }
  };

  const handleCreateSession = async (e) => {
    e.preventDefault();
    const form = e.currentTarget;
    if (form.checkValidity()) {
      fireLoadingModal({
        title: "Please wait!",
        text: `Please wait while we create a session for you.`,
      });
      createNewSession(email)
        .then((e) => {
          Swal.close();
          if (e === "OK") {
            Swal.fire({
              icon: "success",
              title: "Check your email for an SID",
              text: `We have sent an email to ${email}. Please copy the Session ID and enter in the SID field to proceed`,
            });
          } else if (e === "invalid_email") {
            Swal.fire({
              icon: "error",
              title: "Your email is not in the whitelist",
              text: `Unfortunately the email you entered (${email}) is not allowed to use our service!`,
            });
          } else {
            Swal.fire({
              icon: "error",
              title: "Server Down!",
              html: 'Contact us via <a href="mailto: info@abrutech.com">info@abrutech.com</a>',
            });
          }
        })
        .catch((e) => {
          console.log(e);
          Swal.close();
        });
    }
  };

  return (
    <Row className="mt-5 justify-content-center">
      <Card className={css(styles.container)}>
        <Card.Body>
          <Form onSubmit={handleCreateSession}>
            <TextField
              className="w-100"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              id="email"
              label="Enter the email address"
              placeholder="example@google.com"
              helperText="Don't have an SID? Create one here."
            />
            <Button
              className="my-2"
              type="submit"
              variant="contained"
              color="primary"
            >
              Create New Session
            </Button>
          </Form>
          <hr />
          <Form onSubmit={handleVerifySid}>
            <TextField
              required
              className="w-100"
              value={sid}
              onChange={(e) => setSid(e.target.value)}
              id="sid"
              label="Session ID (SID)"
              placeholder="Eg: KTSG-T35F"
              helperText="Already have an SID? Verify it here"
            />
            <Button
              className="my-2"
              type="submit"
              variant="contained"
              color="primary"
            >
              Verify SID
            </Button>
          </Form>
        </Card.Body>
      </Card>
    </Row>
  );
};

const styles = StyleSheet.create({
  container: {
    maxWidth: 315,
  },
});

export default SessionSetupView;
