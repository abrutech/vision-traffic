import React, { useContext } from "react";
import { Nav, Navbar, NavDropdown } from "react-bootstrap";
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
          <Nav.Link href="#features">Features</Nav.Link>
          <Nav.Link href="#pricing">Pricing</Nav.Link>
          <NavDropdown title="More" id="collasible-nav-dropdown">
            <NavDropdown.Item href="#action/3.1">Action</NavDropdown.Item>
            <NavDropdown.Item href="#about">About Us</NavDropdown.Item>
            <NavDropdown.Divider />
            <NavDropdown.Item href="#action/3.4">
              Separated link
            </NavDropdown.Item>
          </NavDropdown>
        </Nav>
        {sid ? (
          <Nav>
            <Nav.Link>Session ID: {sid}</Nav.Link>
            <Nav.Link
              className="btn btn-danger mr-2"
              href="\"
              onClick={() => setSidContext("")}
            >
              Sign Out
            </Nav.Link>
          </Nav>
        ) : null}
      </Navbar.Collapse>
    </Navbar>
  );
};

export default NavBar;
