// const Uppy = require('@uppy/core')
// const Dashboard = require('@uppy/dashboard')
// const GoogleDrive = require('@uppy/google-drive')
// const Dropbox = require('@uppy/dropbox')
// const Instagram = require('@uppy/instagram')
// const Facebook = require('@uppy/facebook')
// const OneDrive = require('@uppy/onedrive')
// const Webcam = require('@uppy/webcam')
// const ScreenCapture = require('@uppy/screen-capture')
// const ImageEditor = require('@uppy/image-editor')
// const Tus = require('@uppy/tus')

// const uppy = new Uppy({
//   debug: true,
//   autoProceed: false,
//   restrictions: {
//     maxFileSize: 1000000,
//     maxNumberOfFiles: 3,
//     minNumberOfFiles: 2,
//     allowedFileTypes: ['image/*', 'video/*']
//   }
// })
// .use(Dashboard, {
//   trigger: '.UppyModalOpenerBtn',
//   inline: true,
//   target: '.DashboardContainer',
//   replaceTargetContent: true,
//   showProgressDetails: true,
//   note: 'Images and video only, 2–3 files, up to 1 MB',
//   height: 470,
//   metaFields: [
//     { id: 'name', name: 'Name', placeholder: 'file name' },
//     { id: 'caption', name: 'Caption', placeholder: 'describe what the image is about' }
//   ],
//   browserBackButtonClose: false
// })
// .use(GoogleDrive, { target: Dashboard, companionUrl: 'https://companion.uppy.io' })
// .use(Dropbox, { target: Dashboard, companionUrl: 'https://companion.uppy.io' })
// .use(Instagram, { target: Dashboard, companionUrl: 'https://companion.uppy.io' })
// .use(Facebook, { target: Dashboard, companionUrl: 'https://companion.uppy.io' })
// .use(OneDrive, { target: Dashboard, companionUrl: 'https://companion.uppy.io' })
// .use(Webcam, { target: Dashboard })
// .use(ScreenCapture, { target: Dashboard })
// .use(ImageEditor, { target: Dashboard })
// .use(Tus, { endpoint: 'https://tusd.tusdemo.net/files/' })
// .use(DropTarget, {target: document.body })

// uppy.on('complete', result => {
//   console.log('successful files:', result.successful)
//   console.log('failed files:', result.failed)
// })

//-------------------------------------
import React from "react";
import Uppy from "@uppy/core";
import axios from "axios";
import { DragDrop, StatusBar } from "@uppy/react";
import AwsS3 from "@uppy/aws-s3";

import '@uppy/core/dist/style.css'
import '@uppy/status-bar/dist/style.css'

const uppy = new Uppy({
  meta: { type: "avatar" },
  restrictions: { maxNumberOfFiles: 1 },
  autoProceed: true,
});

// uppy.use(Tus, { endpoint: "https://tusd.tusdemo.net/files/" });
uppy.use(AwsS3, {
  getUploadParameters(file) {
    // Send a request to our PHP signing endpoint.
    
    return axios.post(
      `https://f8vz7g4162.execute-api.ap-northeast-1.amazonaws.com/dev/geturl`,
      { body: { filename: file.data?.name } },
      {
        headers: {
          accept: 'text/json',
          'content-type': 'text/json'
        },
      }
    ).then(({ data }) => {
      // Return an object in the correct shape.
      return {
        method: 'PUT',
        url: data,
        // Provide content type header required by S3
        headers: {
          'Content-Type': file.type
        }
      }
    })
  }
});

uppy.on("complete", (result) => {
  console.log(result);
  //   const url = result.successful[0].uploadURL;
  //   store.dispatch({
  //     type: "SET_USER_AVATAR_URL",
  //     payload: { url: url },
  //   });
});

const UppyComp = ({ currentAvatar }) => {
  return (
    <div>
      <img src={currentAvatar} alt="Current Avatar" />
      <DragDrop
        uppy={uppy}
        locale={{
          strings: {
            // Text to show on the droppable area.
            // `%{browse}` is replaced with a link that opens the system file selection dialog.
            dropHereOr: "Drop here or %{browse}",
            // Used as the label for the link that opens the system file selection dialog.
            browse: "browse",
          },
        }}
      />
      <StatusBar
      uppy={uppy}
      hideUploadButton
      hideAfterFinish={false}
      showProgressDetails
    />
    
    </div>
  );
};

export default UppyComp;
