import React, { useContext } from "react";

import Button from "@material-ui/core/Button";
import { Nav, Navbar } from "react-bootstrap";
// import { Nav, Navbar, NavDropdown } from "react-bootstrap";

import { FEEDBACK_FORM_URL } from "../services/apiCalls";
import { SidContext } from "./../App";

const NavBar = ({ setSidContext }) => {
  const sid = useContext(SidContext);
  return (
    <Navbar
      className="px-2"
      collapseOnSelect
      expand="lg"
      bg="dark"
      variant="dark"
    >
      <Navbar.Brand href="/">ABRUTECH</Navbar.Brand>
      <Navbar.Toggle aria-controls="responsive-navbar-nav" />
      <Navbar.Collapse id="responsive-navbar-nav">
        <Nav className="me-auto">
          {/* <Nav.Link href="#features">Features</Nav.Link>
          <Nav.Link href="#pricing">Pricing</Nav.Link>
          <NavDropdown title="More" id="collasible-nav-dropdown">
            <NavDropdown.Item href="#action/3.1">Action</NavDropdown.Item>
            <NavDropdown.Item href="#about">About Us</NavDropdown.Item>
            <NavDropdown.Divider />
            <NavDropdown.Item href="#action/3.4">
              Separated link
            </NavDropdown.Item>
          </NavDropdown> */}
        </Nav>
        <Nav>
          {sid ? (
            <>
              <Nav.Item style={{ color: "white" }} className="my-auto">
                Session ID: {sid}
              </Nav.Item>
              <Nav.Link href="\">
                <Button
                  variant="contained"
                  color="secondary"
                  size="small"
                  onClick={() => setSidContext("")}
                >
                  Sign Out
                </Button>
              </Nav.Link>
            </>
          ) : null}
          <Nav.Link href={FEEDBACK_FORM_URL} target="_blank" rel="noreferrer">
            <Button variant="contained" color="primary" size="small">
              Feedback
            </Button>
          </Nav.Link>
        </Nav>
      </Navbar.Collapse>
    </Navbar>
  );
};

export default NavBar;
