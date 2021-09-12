import React, { useContext, useEffect, useState } from "react";
import { getClasses, getAllSheetUrl } from "../services/apiCalls";
import { Col, Row, Tab, Tabs } from "react-bootstrap";

import Swal from "sweetalert2";

import fireLoadingModal from "./../utilities/fireLoadingModal";
import { SidContext } from "../App";
import StageTracker from "./StageTracker";
import StreamTrackingView from "./StreamTrackingView";

const RunningSection = ({ setStage }) => {
  const sid = useContext(SidContext);

  const [loading, setLoading] = useState(true);
  const [streamNames, setStreamNames] = useState([]);
  const [streams, setStreams] = useState({});
  const [activeStream, setActiveStream] = useState();

  useEffect(() => {
    (async () => {
      fireLoadingModal({
        title: "Please wait!",
      });
      const activeVehicleClasses = await getClasses(sid, "all");
      console.log("activeVehicleClasses", activeVehicleClasses);

      const streamNames = Object.keys(activeVehicleClasses);
      const sheetUrls = await getAllSheetUrl(sid);

      const streamsInit = {};

      streamNames.forEach((stream) => {
        streamsInit[stream] = {
          streamLabel: stream,
          sheetUrl: sheetUrls[stream],
          activeVehicleClasses: activeVehicleClasses[stream],
          countType: "all_time",
          imageStreamUrlSuffix: `${sid}/${stream}?filetype=webp`,
        };
      });

      setStreams(streamsInit);
      setStreamNames(streamNames);
      setActiveStream(streamNames[0]);
      setLoading(false);
      Swal.close();
    })();
  }, [sid]);

  if (loading) return null;

  //   const submitReady = !Object.entries(streams).some(
  //     ([k, v]) => v.counters.length === 0
  //   );
  console.log("streams", streams);

  return (
    <React.Fragment>
      <StageTracker currentStage={2} />
      <Row className="mx-2 px-2 mt-3">
        <h3>Tracking Section</h3>
        <Col>
          <Tabs
            id="controlled-tabs-running"
            activeKey={activeStream}
            className="mb-3"
            onSelect={(k) => setActiveStream(k)}
          >
            {streamNames.map((streamName) => (
              <Tab
                key={streamName}
                eventKey={streamName}
                title={streamName.replace(/\.[^/.]+$/, "")}
              />
            ))}
          </Tabs>
          <StreamTrackingView
            sid={sid}
            stream={streams[activeStream]}
            setStream={(stream) =>
              setStreams({ ...streams, [activeStream]: stream })
            }
          />
        </Col>
      </Row>
    </React.Fragment>
  );
};

export default RunningSection;
