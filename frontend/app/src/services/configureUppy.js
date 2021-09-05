import AwsS3 from "@uppy/aws-s3";
import axios from "axios";
import Swal from "sweetalert2";
import Uppy from "@uppy/core";

import { ALLOWED_FILE_TYPES, FILE_LIMIT } from "./constants";
import {
  copyFromS3,
  setSessionStatusUploaded,
  UPPY_S3_UPLOAD_ENDPOINT,
} from "./apiCalls";
import fireLoadingModal from "./../utilities/fireLoadingModal";

export function configureUppy(sid, onUploadComplete) {
  const uppy = new Uppy({
    meta: { type: "uploader" },
    restrictions: {
      maxNumberOfFiles: FILE_LIMIT,
      allowedFileTypes: ALLOWED_FILE_TYPES,
    },
    autoProceed: false,
    allowMultipleUploads: false,
    logger: Uppy.debugLogger, // for degbugging only
  });

  uppy.use(AwsS3, {
    getUploadParameters(file) {
      // Send a request to our PHP signing endpoint.
      console.log("file:", file);
      const fileName = file.name;
      console.log({ body: { filename: fileName, sid } });
      return axios
        .get(`${UPPY_S3_UPLOAD_ENDPOINT}/${sid}/${fileName}`)
        .then(({ data }) => {
          // Return an object in the correct shape.
          return {
            method: "PUT",
            url: data.body,
            // Provide content type header required by S3
            headers: {
              "Content-Type": file.type,
            },
          };
        });
    },
  });

  uppy.on("complete", (result) => {
    console.log("Upload Complete: ", result);
    const { successful, failed } = result;
    if (!failed.length) {
      const successfulFileNames = successful.map((f) => f.name);
      fireLoadingModal({
        title: "Please wait!",
        text: `We are analyzing the video(s). Please wait.`,
      });
      setSessionStatusUploaded(sid).then((result) => {
        if (result === "OK") {
          copyFromS3(sid, successfulFileNames)
            .then((result) => {
              Swal.close();
              onUploadComplete();
            })
            .catch((result) => console.log(result));
        }
      });
    } else {
      Swal.fire({
        icon: "error",
        title: "Failed to upload!",
        text: `Some files failed to upload. Please retry`,
      });
    }
  });

  return uppy;
}
