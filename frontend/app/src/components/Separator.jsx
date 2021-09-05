import React from "react";

import { Col, Row } from "react-bootstrap";

const Separator = ({ text = "or" }) => {
  return (
    <Row className="my-2">
      <Col>
        <hr />
      </Col>
      <span className="p-0" style={{ width: "revert", color: "black" }}>
        {text}
      </span>
      <Col>
        <hr />
      </Col>
    </Row>
  );
};

export default Separator;
