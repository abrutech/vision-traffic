import React, { useEffect, useContext, useState } from "react";

import { Dashboard } from "@uppy/react";
import { Spinner } from "react-bootstrap";

import { configureUppy } from "./../services/configureUppy";
import { FLOW_STAGES } from "./../services/constants";
import { SidContext } from "./../App";

const UppyComponent = ({ setStage }) => {
  const sid = useContext(SidContext);
  const [uppy, setUppy] = useState();

  useEffect(() => {
    const result = configureUppy(sid, () =>
      setStage(FLOW_STAGES.COUNTER_CONFIG)
    );
    setUppy(result);
  }, [sid, setStage, setUppy]);

  if (!uppy) return <Spinner animation="grow" />;
  return (
    <div>
      <Dashboard
        uppy={uppy}
        height={400}
        showLinkToFileUploadResult={false}
        showProgressDetails={true}
        note="Please only upload video files"
        doneButtonHandler={null}
        locale={{
          strings: {
            // Text to show on the droppable area.
            // `%{browse}` is replaced with a link that opens the system file selection dialog.
            dropHereOr: "Drop video file(s) here or %{browse}",
            // Used as the label for the link that opens the system file selection dialog.
            browse: "browse",
          },
        }}
      />
    </div>
  );
};

export default UppyComponent;
