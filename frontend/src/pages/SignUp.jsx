import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useForm } from "react-hook-form";
import { signupUser } from "../services/api";

const SignUp = () => {
  const navigate = useNavigate();
  const [apiError, setApiError] = useState("");
  const [loading, setLoading] = useState(false);

  const {
    register,
    handleSubmit,
    watch,
    formState: { errors },
  } = useForm();

  const password = watch("password");

  const onSubmit = async (data) => {
    setApiError("");
    setLoading(true);

    const payload = {
      firstName: data.firstName,
      lastName: data.lastName,
      email: data.email,
      phone: data.phone,
      password: data.password,
    };

    try {
      await signupUser(payload);
      alert("Account created successfully! Please sign in.");
      navigate("/signin");
    } catch (err) {
      setApiError(err.message || "Failed to create account. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-wrapper">
      <div className="auth-card">
        <h2 className="auth-title">Create Account</h2>

        {apiError && (
          <div className="alert alert-danger py-2" role="alert">
            {apiError}
          </div>
        )}

        <form onSubmit={handleSubmit(onSubmit)}>
          {/* First Name */}
          <div className="mb-3">
            <input
              type="text"
              placeholder="First Name"
              className={`form-control ${
                errors.firstName ? "is-invalid" : ""
              }`}
              {...register("firstName", {
                required: "First Name is required",
                minLength: {
                  value: 2,
                  message: "Minimum 2 characters required",
                },
                pattern: {
                  value: /^[A-Za-z\s]+$/,
                  message: "Only alphabets allowed",
                },
              })}
            />
            <div className="invalid-feedback">
              {errors.firstName?.message}
            </div>
          </div>

          {/* Last Name */}
          <div className="mb-3">
            <input
              type="text"
              placeholder="Last Name"
              className={`form-control ${
                errors.lastName ? "is-invalid" : ""
              }`}
              {...register("lastName", {
                required: "Last Name is required",
              })}
            />
            <div className="invalid-feedback">
              {errors.lastName?.message}
            </div>
          </div>

          {/* Email */}
          <div className="mb-3">
            <input
              type="email"
              placeholder="Email Address"
              className={`form-control ${
                errors.email ? "is-invalid" : ""
              }`}
              {...register("email", {
                required: "Email is required",
                pattern: {
                  value: /^[^\s@]+@[^\s@]+\.[^\s@]+$/,
                  message: "Enter valid email",
                },
              })}
            />
            <div className="invalid-feedback">
              {errors.email?.message}
            </div>
          </div>

          {/* Phone */}
          <div className="mb-3">
            <input
              type="tel"
              placeholder="Phone Number"
              className={`form-control ${
                errors.phone ? "is-invalid" : ""
              }`}
              {...register("phone", {
                required: "Phone Number is required",
                pattern: {
                  value: /^[0-9]{10}$/,
                  message: "Enter valid 10 digit mobile number",
                },
              })}
            />
            <div className="invalid-feedback">
              {errors.phone?.message}
            </div>
          </div>

          {/* Password */}
          <div className="mb-3">
            <input
              type="password"
              placeholder="Password"
              className={`form-control ${
                errors.password ? "is-invalid" : ""
              }`}
              {...register("password", {
                required: "Password is required",
                minLength: {
                  value: 6,
                  message: "Password must be at least 6 characters",
                },
              })}
            />
            <div className="invalid-feedback">
              {errors.password?.message}
            </div>
          </div>

          {/* Confirm Password */}
          <div className="mb-3">
            <input
              type="password"
              placeholder="Confirm Password"
              className={`form-control ${
                errors.confirmPassword ? "is-invalid" : ""
              }`}
              {...register("confirmPassword", {
                required: "Confirm Password is required",
                validate: (value) =>
                  value === password || "Passwords do not match",
              })}
            />
            <div className="invalid-feedback">
              {errors.confirmPassword?.message}
            </div>
          </div>

          {/* Terms */}
          <div className="form-check mb-3">
            <input
              type="checkbox"
              className="form-check-input"
              id="terms"
              {...register("terms", {
                required: "Please accept Terms & Conditions",
              })}
            />

            <label className="form-check-label" htmlFor="terms">
              I agree to Terms & Conditions
            </label>

            {errors.terms && (
              <div className="text-danger small">
                {errors.terms.message}
              </div>
            )}
          </div>

          <button
            type="submit"
            className="btn btn-primary w-100 auth-btn"
            disabled={loading}
          >
            {loading ? "Creating Account..." : "Create Account"}
          </button>
        </form>

        <p className="text-center mt-4">
          Already have an account?
          <Link to="/signin" className="ms-1 text-decoration-none">
            Login
          </Link>
        </p>
      </div>
    </div>
  );
};

export default SignUp;