import React from "react";
import ControlButtonGroup from "./ControlButtonGroup";
import { Button, Col, Form, Row } from "react-bootstrap";
import { LINE_TYPES_OBJECT } from "./../services/constants";

const ControlFlowComponent = ({
  selectedCounter,
  reRender,
  counters,
  onDeleteCounter,
  handleLabelChange,
}) => {
  const { countLine, exitLine } = selectedCounter || {};
  const noCounterSelected = !selectedCounter;
  const hasTurningMovement = !!selectedCounter?.hasTurningMovement;
  const measureSpeed = !!selectedCounter?.measureSpeed;

  return (
    <div>
      <Form.Group controlId="counterName">
        <h5>Counter Name</h5>
        <Form.Control
          style={{ maxWidth: 300 }}
          type="input"
          disabled={noCounterSelected}
          onChange={(e) => {
            handleLabelChange(selectedCounter, e.target.value);
          }}
          value={selectedCounter?.label || ""}
          placeholder="Select counter.."
        />
        <Form.Text className="text-muted">Change the counter name.</Form.Text>
      </Form.Group>
      {/* <Form.Control
        style={{ width: 300 }}
        type="input"
        disabled={noCounterSelected}
        onChange={(e) => {
          handleLabelChange(selectedCounter, e.target.value);
        }}
        value={selectedCounter?.label || ""}
        placeholder="Select counter.."
      /> */}
      <hr />
      <ControlButtonGroup
        label="Count line"
        isDrawDisabled={noCounterSelected || countLine}
        isDeleteDisabled={noCounterSelected || !countLine}
        onDeleteClick={() => {
          selectedCounter.deleteLine(LINE_TYPES_OBJECT.COUNT_LINE);
          reRender(counters);
        }}
      ></ControlButtonGroup>
      <hr />
      <Form.Group className="mb-2" controlId="exitLine">
        <Form.Check
          checked={hasTurningMovement}
          disabled={noCounterSelected}
          onChange={() => {
            selectedCounter.toggleTurningMovement();
            reRender(counters);
          }}
          type="checkbox"
          label="Need Turning Movement?"
        />
      </Form.Group>
      <ControlButtonGroup
        label="Exit line"
        isDrawDisabled={noCounterSelected || exitLine}
        isDeleteDisabled={noCounterSelected || !exitLine}
        onDeleteClick={() => {
          selectedCounter.deleteLine(LINE_TYPES_OBJECT.EXIT_LINE);
          reRender(counters);
        }}
      ></ControlButtonGroup>
      <hr />

      <Form.Group className="mb-2" controlId="speed">
        <div className="d-flex mb-2 align-items-center">
          <h5 className="mb-0">Speed Line (Optional)</h5>
          {measureSpeed ? (
            <i className="mx-1 fa fa-lg fa-check-circle text-success" />
          ) : null}
        </div>
        <Form.Check
          checked={measureSpeed}
          disabled={noCounterSelected}
          // onChange={(e) => {
          //   const checked = e.target.value;
          //   if (checked) {
          //     selectedCounter.deleteLine(LINE_TYPES_OBJECT.SPEED_LINE);
          //   } else {
          //     // set necessary stuff to create new speed line
          //   }
          //   reRender(counters);
          // }}
          onChange={() => {
            selectedCounter.toggleMeasureSpeed();
            reRender(counters);
          }}
          type="checkbox"
          label="Measure Speed?"
        />
      </Form.Group>
      <Row className="mb-4">
        <Form.Group controlId="counterName">
          <Col className="d-flex align-items-center">
            <Form.Control
              style={{ width: 100 }}
              type="input"
              disabled={noCounterSelected || !measureSpeed}
              onChange={(e) => {
                selectedCounter.speedLine.setPerpendicularDistance(
                  e.target.value
                );
                reRender(counters);
              }}
              value={
                selectedCounter?.speedLine?.realPerpendicularDistance || ""
              }
              placeholder="Eg: 10"
            />
            <Form.Text className="text-muted mx-2 my-0">
              <h6 className="m-0">m</h6>
            </Form.Text>
          </Col>
        </Form.Group>
      </Row>
      {/* <Form.Group as={Col} md="4" controlId="speedDistance">
              <Form.Label>First name</Form.Label>
              <Form.Control
                type="text"
                name="firstName"
                value={values.firstName}
                onChange={handleChange}
                isValid={touched.firstName && !errors.firstName}
              />
              <Form.Control.Feedback tooltip>Looks good!</Form.Control.Feedback>
            </Form.Group> */}

      <Row className="px-1 mb-2">
        <Button
          className=""
          variant="danger"
          disabled={noCounterSelected}
          onClick={() => onDeleteCounter(selectedCounter)}
        >
          Delete Counter
        </Button>
      </Row>
    </div>
  );
};

export default ControlFlowComponent;
