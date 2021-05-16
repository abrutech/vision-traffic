import React, { useState } from "react";
import Uppy from "@uppy/core";
import axios from "axios";
import { Dashboard } from "@uppy/react";
import AwsS3 from "@uppy/aws-s3";

import "@uppy/core/dist/style.css";
import "@uppy/status-bar/dist/style.css";
import "@uppy/dashboard/dist/style.css";

const uppy = new Uppy({
  meta: { type: "avatar" },
  restrictions: { maxNumberOfFiles: 1 },
  autoProceed: true,
});

// uppy.use(Tus, { endpoint: "https://tusd.tusdemo.net/files/" });
uppy.use(AwsS3, {
  getUploadParameters(file) {
    // Send a request to our PHP signing endpoint.
    console.log(file);
    return axios
      .post(
        `https://f8vz7g4162.execute-api.ap-northeast-1.amazonaws.com/dev/geturl`,
        { body: { filename: file.data?.name } },
        {
          headers: {
            accept: "text/json",
            "content-type": "text/json",
          },
        }
      )
      .then(({ data }) => {
        // Return an object in the correct shape.
        return {
          method: "PUT",
          url: data,
          // Provide content type header required by S3
          headers: {
            "Content-Type": file.type,
          },
        };
      });
  },
});

uppy.on("file-added", (file) => {
  console.log("Added file", file.source);
});

const onsubmit = async () => {
  console.log("calling lambda");
  const result = await axios.post(
    `https://f8vz7g4162.execute-api.ap-northeast-1.amazonaws.com/dev/echo`,
    { body: { filename: "2.png" } },
    {
      headers: {
        accept: "text/json",
        "content-type": "text/json",
      },
    }
  );
  console.log(result);
};

const UppyComp = ({ currentAvatar }) => {
  const [uploadComplete, setUploadComplete] = useState(false);

  uppy.on("complete", (result) => {
    setUploadComplete(true);
  });
  return (
    <div>
      <img src={currentAvatar} alt="Current Avatar" />
      <Dashboard uppy={uppy} />
      {uploadComplete ? (
        <button className="btn btn-primary m-3" onClick={onsubmit}>
          Launch Lambda
        </button>
      ) : null}
      <p></p>
    </div>
  );
};

export default UppyComp;
