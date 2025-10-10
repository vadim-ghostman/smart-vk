"use client";

import React from "react";
import { Monitor, Activity, Users, Clock } from "lucide-react";
import { Card, CardContent, CardHeader } from "../../../components/ui/Card";
import { Badge } from "../../../components/ui/Badge";

export default function LiveMonitoringPage() {
  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">
            Živé monitorovanie
          </h1>
          <p className="text-gray-600">
            Sledujte prebiehajúce testy v reálnom čase
          </p>
        </div>
        <Badge variant="success" className="text-sm">
          <Activity className="w-3 h-3 mr-1" />
          Systém aktívny
        </Badge>
      </div>

      <Card>
        <CardContent className="p-6">
          <div className="flex items-center justify-center h-64">
            <div className="text-center">
              <Monitor className="w-12 h-12 text-gray-400 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-gray-900 mb-2">
                Živé monitorovanie
              </h3>
              <p className="text-gray-600">
                Funkcia bude implementovaná v ďalšej fáze
              </p>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
