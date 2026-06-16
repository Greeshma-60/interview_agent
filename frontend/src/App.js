import {
  Box,
  Container,
  Typography,
  Paper,
  Chip
} from "@mui/material";

import {
  Psychology,
  FiberManualRecord,
  Warning
} from "@mui/icons-material";

import { useEffect, useState } from "react";

function App() {

  const [direction, setDirection] =
    useState("CENTER");

  const [warning, setWarning] =
    useState("NO WARNING");

  const [connected, setConnected] =
    useState(false);

  // --------------------------------
  // LIVE API CONNECTION
  // --------------------------------

  useEffect(() => {

    const fetchData = async () => {

      try {

        const response = await fetch(
          "http://localhost:5000/direction"
        );

        const data = await response.json();

        console.log("LIVE DATA:", data);

        setDirection(data.direction);

        setWarning(data.warning);

        setConnected(true);

      }

      catch (error) {

        console.log(
          "FETCH ERROR:",
          error
        );

        setConnected(false);

      }

    };

    // First fetch

    fetchData();

    // Live updates

    const interval = setInterval(
      fetchData,
      200
    );

    return () => clearInterval(interval);

  }, []);

  // --------------------------------
  // WARNING COLOR
  // --------------------------------

  const getWarningColor = () => {

    if (warning === "NO WARNING") {

      return "#22c55e";
    }

    return "#ef4444";
  };

  return (

    <Box
      sx={{
        minHeight: "100vh",
        background:
          "linear-gradient(to bottom right, #020617, #0f172a, #111827)",
        padding: 2
      }}
    >

      <Container maxWidth="xl">

        {/* HEADER */}

        <Paper
          elevation={8}
          sx={{
            background: "#0f172a",
            color: "white",
            padding: 3,
            borderRadius: 4,
            mb: 2
          }}
        >

          <Box
            sx={{
              display: "flex",
              justifyContent:
                "space-between",
              alignItems: "center",
              flexWrap: "wrap",
              gap: 2
            }}
          >

            <Box
              sx={{
                display: "flex",
                alignItems: "center",
                gap: 2
              }}
            >

              <Psychology
                sx={{
                  fontSize: 50,
                  color: "#38bdf8"
                }}
              />

              <Box>

                <Typography
                  variant="h3"
                  fontWeight="bold"
                >
                  AI Proctoring System
                </Typography>

                <Typography
                  variant="body1"
                  sx={{
                    color: "#cbd5e1"
                  }}
                >
                  Live Head Tracking &
                  Device Detection
                </Typography>

              </Box>

            </Box>

            {/* LIVE */}

            <Paper
              sx={{
                background: "#111827",
                color: "white",
                padding: 2,
                borderRadius: 3
              }}
            >

              <Box
                sx={{
                  display: "flex",
                  alignItems: "center",
                  gap: 1
                }}
              >

                <FiberManualRecord
                  sx={{
                    color:
                      connected
                        ? "#22c55e"
                        : "#ef4444"
                  }}
                />

                <Typography
                  fontWeight="bold"
                >
                  {
                    connected
                      ? "LIVE"
                      : "DISCONNECTED"
                  }
                </Typography>

              </Box>

            </Paper>

          </Box>

        </Paper>

        {/* MAIN */}

        <Paper
          elevation={10}
          sx={{
            background: "#020617",
            borderRadius: 4,
            overflow: "hidden",
            border:
              "2px solid #0ea5e9"
          }}
        >

          {/* CAMERA AREA */}

          <Box
            sx={{
              height: "45vh",
              background:
                "linear-gradient(to bottom right, #111827, #1e293b)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              position: "relative"
            }}
          >

            <Psychology
              sx={{
                fontSize: 180,
                color: "#38bdf8",
                opacity: 0.15
              }}
            />

            <Box
              sx={{
                position: "absolute",
                width: 220,
                height: 220,
                border:
                  "4px solid #22c55e",
                borderRadius: 4,
                boxShadow:
                  "0 0 25px #22c55e"
              }}
            />

            <Chip
              label="LIVE TRACKING"
              color="error"
              sx={{
                position: "absolute",
                top: 15,
                left: 15,
                fontWeight: "bold"
              }}
            />

          </Box>

          {/* STATUS */}

          <Box
            sx={{
              display: "grid",
              gridTemplateColumns:
                "1fr 1fr",
              gap: 2,
              padding: 3
            }}
          >

            {/* DIRECTION */}

            <Paper
              sx={{
                background: "#111827",
                padding: 3,
                borderRadius: 3,
                textAlign: "center"
              }}
            >

              <Typography
                variant="h6"
                sx={{
                  color: "#cbd5e1",
                  mb: 2
                }}
              >
                CURRENT DIRECTION
              </Typography>

              <Typography
                variant="h2"
                fontWeight="bold"
                sx={{
                  color: "#22c55e"
                }}
              >
                {direction}
              </Typography>

            </Paper>

            {/* WARNING */}

            <Paper
              sx={{
                background: "#111827",
                padding: 3,
                borderRadius: 3,
                textAlign: "center"
              }}
            >

              <Box
                sx={{
                  display: "flex",
                  justifyContent:
                    "center",
                  alignItems: "center",
                  gap: 1,
                  mb: 2
                }}
              >

                <Warning
                  sx={{
                    color:
                      getWarningColor()
                  }}
                />

                <Typography
                  variant="h6"
                  sx={{
                    color: "#cbd5e1"
                  }}
                >
                  WARNING STATUS
                </Typography>

              </Box>

              <Typography
                variant="h5"
                fontWeight="bold"
                sx={{
                  color:
                    getWarningColor()
                }}
              >
                {warning}
              </Typography>

            </Paper>

          </Box>

        </Paper>

      </Container>

    </Box>
  );
}

export default App;