import React from "react";
import { Button, Row, Col } from "react-bootstrap";

const ControlButtonGroup = ({
  label = "label",
  onDrawClick,
  onDeleteClick,
  isDrawDisabled,
  isDeleteDisabled,
}) => {
  return (
    <Row>
      <Row>
        <Col className="d-flex mb-2 align-items-center">
          <h5 className="mb-0">{label}</h5>
          {isDrawDisabled && !isDeleteDisabled ? (
            <i className="mx-1 fa fa-lg fa-check-circle text-success" />
          ) : null}
        </Col>
      </Row>
      <Row className="mb-2">
        <Col>
          {/* Figure out a purpose for the Draw button */}
          {/* <Button
            variant={isDrawDisabled ? "secondary" : "success"}
            onClick={onDrawClick}
            disabled={isDrawDisabled}
          >
            Draw
          </Button> */}
          <Button
            className="mx-2"
            variant={isDeleteDisabled ? "secondary" : "danger"}
            onClick={onDeleteClick}
            disabled={isDeleteDisabled}
          >
            Erase
          </Button>
        </Col>
      </Row>
    </Row>
  );
};

export default ControlButtonGroup;
