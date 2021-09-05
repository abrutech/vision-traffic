import React, { useState } from "react";

import { Button, Col, Row, Form } from "react-bootstrap";
import Swal from "sweetalert2";
import {
  copyFromS3,
  createNewSession,
  getS3FilePaths,
  verifySid,
} from "../services/apiCalls";
import { FLOW_STAGES, SESSION_STATUS } from "../services/constants";
import { css, StyleSheet } from "aphrodite";
import classNames from "classnames";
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
          if (e !== "invalid_email") {
            Swal.fire({
              icon: "success",
              title: "Check your email for an SID",
              text: `We have sent an email to ${email}. Please copy the Session ID and enter in the SID field to proceed`,
            });
          } else {
            Swal.fire({
              icon: "error",
              title: "Your email is not in the whitelist",
              text: `Unfortunately the email you entered (${email}) is not allowed to use our service!`,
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
    <Row className="m-5 px-5 justify-content-center">
      <Col className={classNames(css(styles.container), "p-3")}>
        <Form onSubmit={handleCreateSession}>
          <Form.Group controlId="emailAddress">
            <Form.Label>Email Address</Form.Label>
            <Form.Control
              required
              type="email"
              placeholder="Enter email.."
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            ></Form.Control>
            <Form.Control.Feedback>Looks good!</Form.Control.Feedback>
            <Form.Control.Feedback type="invalid">
              Not a valid Email!
            </Form.Control.Feedback>
          </Form.Group>
          <Button className="my-2" variant="outline-primary" type="submit">
            Create New Session
          </Button>
        </Form>
        <hr />
        <Form onSubmit={handleVerifySid}>
          <Form.Group>
            <Form.Label>Session ID (SID)</Form.Label>
            <Form.Control
              type="text"
              placeholder="Enter Session ID.."
              value={sid}
              onChange={(e) => setSid(e.target.value)}
            ></Form.Control>
          </Form.Group>
          <Button className="my-2" variant="outline-primary" type="submit">
            Verify SID
          </Button>
        </Form>
      </Col>
    </Row>
  );
};

const styles = StyleSheet.create({
  container: {
    border: "1px solid grey",
    borderRadius: 10,
    boxShadow: "0 0 20px -10px #000",
    maxWidth: 315,
  },
});

export default SessionSetupView;
