"use client";

import React from "react";
import { BarChart3, Plus, Settings } from "lucide-react";
import { Card, CardContent, CardHeader } from "../../../components/ui/Card";
import { Button } from "../../../components/ui/Button";

export default function EvaluationSetupPage() {
  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">
            Nastavenie hodnotenia
          </h1>
          <p className="text-gray-600">
            Konfigurujte kritériá a procesy hodnotenia
          </p>
        </div>
        <Button leftIcon={<Plus className="w-4 h-4" />}>
          Vytvoriť nové kritérium
        </Button>
      </div>

      <Card>
        <CardContent className="p-6">
          <div className="flex items-center justify-center h-64">
            <div className="text-center">
              <BarChart3 className="w-12 h-12 text-gray-400 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-gray-900 mb-2">
                Nastavenie hodnotenia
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
