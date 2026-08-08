import { useEffect, useState } from "react";
import { Button, Card, Container, Spinner, Alert } from "react-bootstrap";
import { useNavigate } from "react-router-dom";
import { fetchUserProfile } from "../services/api";

const Home = () => {
  const navigate = useNavigate();
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const loadProfile = async () => {
      try {
        const profile = await fetchUserProfile();
        setUser(profile);
        localStorage.setItem("user", JSON.stringify(profile));
      } catch (err) {
        console.error("Failed to load user profile:", err);
        setError("Session expired or invalid. Please sign in again.");
        localStorage.removeItem("token");
        localStorage.removeItem("user");
        setTimeout(() => {
          navigate("/signin");
        }, 1500);
      } finally {
        setLoading(false);
      }
    };

    loadProfile();
  }, [navigate]);

  const logout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("user");
    navigate("/signin");
  };

  if (loading) {
    return (
      <Container className="py-5 d-flex justify-content-center align-items-center" style={{ minHeight: "60vh" }}>
        <Spinner animation="border" variant="primary" />
      </Container>
    );
  }

  return (
    <Container className="py-5 d-flex justify-content-center">
      <Card
        className="shadow"
        style={{
          width: "420px",
          borderRadius: "15px",
        }}
      >
        <Card.Body>
          {error ? (
            <Alert variant="warning">{error}</Alert>
          ) : (
            <>
              <div className="text-center mb-4">
                <h3>
                  {user?.firstName} {user?.lastName}
                </h3>
                <p className="text-muted">Welcome to Dashboard</p>
              </div>

              <hr />

              <p>
                <strong>Email :</strong>
                <br />
                {user?.email}
              </p>

              <p>
                <strong>Phone :</strong>
                <br />
                {user?.phone}
              </p>

              <p>
                <strong>User ID :</strong>
                <br />
                <code style={{ fontSize: "0.85rem" }}>{user?.id}</code>
              </p>

              <p className="text-success small mb-0">
                🔒 Protected by JWT Authentication & Bcrypt Password Hashing
              </p>

              <Button
                variant="danger"
                className="w-100 mt-3"
                onClick={logout}
              >
                Logout
              </Button>
            </>
          )}
        </Card.Body>
      </Card>
    </Container>
  );
};

export default Home;