import React from "react";

import { Button, Card, Col, Row, Spinner } from "react-bootstrap";
import Checkbox from "@material-ui/core/Checkbox";
import classNames from "classnames";
import { css, StyleSheet } from "aphrodite";
import FormControlLabel from "@material-ui/core/FormControlLabel";

function changeAll(obj, value) {
  const newObj = { ...obj };
  Object.keys(obj).forEach((key) => (newObj[key] = value));
  return newObj;
}

const CheckBoxGroup = ({
  activeVehicleClasses,
  disableAll = false,
  onChange = () => {},
}) => {
  const loading = !activeVehicleClasses;

  const bodySection = loading ? (
    <Row className="h-100 justify-content-center align-items-center">
      <Spinner animation="border" />
    </Row>
  ) : (
    <Row>
      {Object.entries(activeVehicleClasses).map(([vehicleClass, isActive]) => (
        <Col
          key={vehicleClass}
          sm={6}
          className="d-flex justify-content-center"
        >
          <FormControlLabel
            control={
              <Checkbox
                checked={isActive}
                disabled={disableAll}
                onChange={(e) => {
                  const { checked } = e.target;
                  const newClasses = {
                    ...activeVehicleClasses,
                    [vehicleClass]: checked,
                  };
                  onChange(newClasses);
                }}
                name={vehicleClass}
                color="primary"
              />
            }
            label={vehicleClass}
          />
        </Col>
      ))}
    </Row>
  );

  return (
    <Card className="h-100">
      <Card.Header className="text-center">Vehicle Classes</Card.Header>
      <Card.Body>{bodySection}</Card.Body>
      <Card.Footer className="d-flex justify-content-around">
        <Button
          disabled={loading || disableAll}
          className={classNames(css(styles.selectAllBtn))}
          size="sm"
          onClick={() => onChange(changeAll(activeVehicleClasses, true))}
        >
          Select all
        </Button>
        <Button
          disabled={loading || disableAll}
          className={classNames(css(styles.clearAllBtn))}
          size="sm"
          onClick={() => onChange(changeAll(activeVehicleClasses, false))}
        >
          Clear all
        </Button>
      </Card.Footer>
    </Card>
  );
};

const styles = StyleSheet.create({
  selectAllBtn: {
    backgroundColor: "#33A64C",
    border: 0,
  },
  clearAllBtn: {
    backgroundColor: "#DB2843",
    border: 0,
  },
});

export default CheckBoxGroup;
