import React from "react";

import { Button, Form, Row, Spinner } from "react-bootstrap";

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
  if (!activeVehicleClasses)
    return (
      <Row className="justify-content-center">
        <Spinner className="text-center" animation="border" />;
      </Row>
    );

  return (
    <>
      <h5 className="mb-3">Select the Vehicle Classes</h5>
      <div className="my-2">
        <Button
          disabled={disableAll}
          className="my-1 mr-2"
          variant="outline-primary"
          size="sm"
          onClick={() => onChange(changeAll(activeVehicleClasses, true))}
        >
          Select all
        </Button>
        <Button
          disabled={disableAll}
          className="my-1"
          variant="outline-primary"
          size="sm"
          onClick={() => onChange(changeAll(activeVehicleClasses, false))}
        >
          Clear all
        </Button>
      </div>
      {Object.entries(activeVehicleClasses).map(([vehicleClass, isActive]) => (
        <Form.Group key={vehicleClass} controlId={vehicleClass}>
          <Form.Check
            type="checkbox"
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
            label={vehicleClass}
          />
        </Form.Group>
      ))}
    </>
  );
};

export default CheckBoxGroup;
