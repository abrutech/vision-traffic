import React, { useState } from "react";

import { FLOW_STAGES } from "../services/constants";
import SessionSetupView from "./SessionSetupView";
import AllDoneSection from "./AllDoneSection";
import UploadSection from "./UploadSection";
import ConfigurationComponent from "./ConfigurationComponent";
import RunningSection from "./RunningSection";

const MainFlowView = ({ setSidContext }) => {
  const [stage, setStage] = useState(FLOW_STAGES.LANDING);

  switch (stage) {
    case FLOW_STAGES.LANDING:
      return (
        <SessionSetupView setStage={setStage} setSidContext={setSidContext} />
      );
    case FLOW_STAGES.UPLOAD_STAGE:
      return <UploadSection setStage={setStage} />;
    case FLOW_STAGES.COUNTER_CONFIG:
      return <ConfigurationComponent setStage={setStage} />;
    case FLOW_STAGES.RUNNING:
      return <RunningSection setStage={setStage} />;
    case FLOW_STAGES.DONE:
      return <AllDoneSection />;
    default:
      return (
        <SessionSetupView setStage={setStage} setSidContext={setSidContext} />
      );
  }
};

export default MainFlowView;
