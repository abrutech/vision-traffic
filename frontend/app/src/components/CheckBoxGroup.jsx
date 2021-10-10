import React from "react";

import Button from "@material-ui/core/Button";
import { Card, Col, Row, Spinner } from "react-bootstrap";
import Checkbox from "@material-ui/core/Checkbox";
import FormControlLabel from "@material-ui/core/FormControlLabel";
import Tooltip from "@material-ui/core/Tooltip";

function changeAll(obj, value) {
  const newObj = { ...obj };
  Object.keys(obj).forEach((key) => (newObj[key] = value));
  return newObj;
}

const CheckBoxGroup = ({
  vehicleClassTooltips,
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
          <Tooltip
            arrow
            title={vehicleClassTooltips[vehicleClass]}
            placement="right"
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
          </Tooltip>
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
          size="small"
          variant="outlined"
          color="primary"
          onClick={() => onChange(changeAll(activeVehicleClasses, true))}
        >
          Select all
        </Button>
        <Button
          disabled={loading || disableAll}
          size="small"
          variant="outlined"
          color="secondary"
          onClick={() => onChange(changeAll(activeVehicleClasses, false))}
        >
          Clear all
        </Button>
      </Card.Footer>
    </Card>
  );
};

export default CheckBoxGroup;
