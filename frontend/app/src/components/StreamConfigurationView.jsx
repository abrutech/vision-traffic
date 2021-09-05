import React from "react";
import { THUMBNAILS_BASE_URL } from "../services/apiCalls";
import RangeSlider from "react-bootstrap-range-slider";
import { Col, Form, Row } from "react-bootstrap";
import { css, StyleSheet } from "aphrodite";
import classNames from "classnames";
import DrawArea from "./DrawArea";
import CheckBoxGroup from "./CheckBoxGroup";
import SelectCounterComponent from "./SelectCounterComponent";
import { Counter } from "./../tools/Counter";
import ControlFlowComponent from "./ControlFlowComponent";

function CreateNewCounter(counterName) {
  if (!counterName) return;
  return new Counter(counterName);
}
function DeleteCounter(counter, counters) {
  if (!counter) return;
  const newCounters = counters.filter((c) => c !== counter);
  const selectedCounter = newCounters.length ? newCounters[0] : null;
  return {
    counters: newCounters,
    selectedCounter,
  };
}

const StreamConfigurationView = ({
  stream,
  setStream,
  // activeVehicleClasses,
  // setActiveVehicleClasses,
}) => {
  const {
    thumbnails,
    activeVehicleClasses,
    counters,
    selectedThumbnail,
    selectedCounter,
    intervalMins,
  } = stream;
  const numberOfThumbnails = thumbnails.length;
  const numberOfCounters = counters.length;
  const imageURL = `${THUMBNAILS_BASE_URL}/${
    thumbnails[selectedThumbnail - 1]
  }`;

  // useEffect(() => {
  //   console.log("StreamConfigurationView:", {
  //     stream,
  //     thumbnails,
  //     activeVehicleClasses,
  //   });
  // }, [stream]);

  const canvasWidth = (window.innerWidth * 3) / 5;
  const canvasHeight = (canvasWidth * 350) / 640;

  return (
    <div>
      <Row>
        <Col sm={3} className={classNames("", css(styles.canvasStyles))}>
          <div className="mt-4 mb-3">
            <SelectCounterComponent
              counters={counters}
              selectedCounter={selectedCounter}
              handleAddNewCounter={(name) => {
                const newCounter = CreateNewCounter(name);
                const counters = [...stream.counters, newCounter];
                setStream({ ...stream, counters, selectedCounter: newCounter });
              }}
              handleChangeSelect={(counter) =>
                setStream({ ...stream, selectedCounter: counter })
              }
            />
            <p className="m-1 text-muted">
              Number of Counters : {numberOfCounters}
            </p>
          </div>
          <ControlFlowComponent
            selectedCounter={selectedCounter}
            reRender={(counters) =>
              setStream({ ...stream, counters: [...counters] })
            }
            counters={counters}
            onDeleteCounter={(counter) => {
              const newCounters = DeleteCounter(counter, counters);
              setStream({ ...stream, ...newCounters });
            }}
            handleLabelChange={(counter, newLabel) => {
              counter.label = newLabel;
              setStream({ ...stream });
            }}
          />
        </Col>
        <Col sm={8}>
          {numberOfThumbnails ? (
            <React.Fragment>
              <Row>
                <div className="mb-5">
                  <RangeSlider
                    value={selectedThumbnail}
                    min={1}
                    max={numberOfThumbnails}
                    tooltip="on"
                    tooltipLabel={() =>
                      `${selectedThumbnail}/${numberOfThumbnails}`
                    }
                    onChange={(event) =>
                      setStream({
                        ...stream,
                        selectedThumbnail: event.target.value,
                      })
                    }
                  />
                </div>
                <Col sm={12} className="">
                  <div id="canvas-div" className="text-center">
                    <DrawArea
                      // canvasClassNames="w-100"
                      canvasRef="canvas"
                      imageURL={imageURL}
                      reRender={(counters) =>
                        setStream({ ...stream, counters: [...counters] })
                      }
                      counters={counters}
                      selectedCounter={selectedCounter}
                      // drawToolStatus={CANVAS_STAGES.DRAWING}
                      // width={640 * 1.37}
                      // height={350 * 1.37}
                      width={canvasWidth}
                      height={canvasHeight}
                      // width={drawAreaWidth}
                      // height={drawAreaHeight}
                    ></DrawArea>
                  </div>
                </Col>
              </Row>
              <Row>
                <Form.Group controlId="interval">
                  <Form.Text>Enter the time interval for stats</Form.Text>
                  <Form.Control
                    style={{ maxWidth: 100 }}
                    type="input"
                    disabled={!stream}
                    onChange={(e) =>
                      setStream({
                        ...stream,
                        intervalMins: parseInt(e.target.value) || 0,
                      })
                    }
                    value={intervalMins}
                    placeholder="Eg: 15"
                  />
                  <Form.Text className="text-muted">mins</Form.Text>
                </Form.Group>
              </Row>
              {/* <Row className="mt-2">
                  <Col sm={10}>
                    <InfoSection />
                    </Col>
                  <Col className="d-flex justify-content-end">
                    <Button
                      className="float-right"
                      variant="success"
                      disabled={!numberOfCounters}
                      onClick={() => {
                        const canvas = document.getElementById("canvas");
                        const config = getCounterConfig(
                          "side_tiny",
                          counters,
                          canvas
                        );
                        console.log([config]);
                        // sendCounterConfig(temp_sid, [config]);
                      }}
                    >
                      Submit
                    </Button>
                  </Col>
                </Row> */}
            </React.Fragment>
          ) : null}
        </Col>
        <Col>
          <CheckBoxGroup
            activeVehicleClasses={activeVehicleClasses}
            disableAll={false} //conditionally change this according to requirement
            onChange={(activeClasses) =>
              setStream({ ...stream, activeVehicleClasses: activeClasses })
            }
          />
        </Col>
      </Row>
    </div>
  );
};

const styles = StyleSheet.create({
  canvasStyles: {
    borderRadius: 10,
    border: "3px solid #ababab",
  },
});

export default StreamConfigurationView;
