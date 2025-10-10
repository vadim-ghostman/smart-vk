import React, { Component, ErrorInfo, ReactNode } from "react";
import { AlertTriangle, RefreshCw, ArrowLeft } from "lucide-react";
import { Button } from "./ui/Button";
import { Card } from "./ui/Card";

interface Props {
  children: ReactNode;
}

interface State {
  hasError: boolean;
  error?: Error;
  errorInfo?: ErrorInfo;
}

export class ErrorBoundary extends Component<Props, State> {
  constructor(props: Props) {
    super(props);
    this.state = { hasError: false };
  }

  static getDerivedStateFromError(error: Error): State {
    return { hasError: true, error };
  }

  componentDidCatch(error: Error, errorInfo: ErrorInfo) {
    this.setState({
      error,
      errorInfo,
    });

    if (process.env.NODE_ENV === "development") {
      console.error("ErrorBoundary caught an error:", error, errorInfo);
    }
  }

  handleReload = () => {
    window.location.reload();
  };

  render() {
    if (this.state.hasError) {
      return (
        <div className="flex flex-col items-center justify-center min-h-screen p-6 bg-gray-50">
          <Card className="max-w-2xl w-full text-center">
            <div className="p-8">
              <AlertTriangle className="w-16 h-16 text-red-500 mx-auto mb-4" />

              <h1 className="text-2xl font-bold text-gray-900 mb-4">
                Niečo sa pokazilo
              </h1>

              <p className="text-gray-600 mb-6">
                Ospravedlňujeme sa za nepríjemnosti. Aplikácia narazila na
                neočakávanú chybu.
              </p>

              {process.env.NODE_ENV === "development" && this.state.error && (
                <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded-lg text-left">
                  <h3 className="text-sm font-medium text-red-800 mb-2">
                    Chyba:
                  </h3>
                  <p className="text-sm text-red-700 font-mono">
                    {this.state.error.message}
                  </p>
                </div>
              )}

              <div className="mt-6 flex flex-col sm:flex-row gap-3 justify-center">
                <Button
                  onClick={this.handleReload}
                  leftIcon={<RefreshCw className="w-4 h-4" />}
                >
                  Obnoviť stránku
                </Button>

                <Button
                  variant="outline"
                  onClick={() => window.history.back()}
                  leftIcon={<ArrowLeft className="w-4 h-4" />}
                >
                  Späť
                </Button>
              </div>
            </div>
          </Card>
        </div>
      );
    }

    return this.props.children;
  }
}
