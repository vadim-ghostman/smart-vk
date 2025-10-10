"use client";

import React from "react";
import { TestTube, Plus, Save, Eye } from "lucide-react";
import { Card, CardContent, CardHeader } from "../../../components/ui/Card";
import { Button } from "../../../components/ui/Button";

export default function TestBuilderPage() {
  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Tvorba testov</h1>
          <p className="text-gray-600">Vytvárajte a upravujte testy</p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" leftIcon={<Eye className="w-4 h-4" />}>
            Náhľad
          </Button>
          <Button variant="outline" leftIcon={<Save className="w-4 h-4" />}>
            Uložiť
          </Button>
          <Button leftIcon={<Plus className="w-4 h-4" />}>Nový test</Button>
        </div>
      </div>

      <Card>
        <CardContent className="p-6">
          <div className="flex items-center justify-center h-64">
            <div className="text-center">
              <TestTube className="w-12 h-12 text-gray-400 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-gray-900 mb-2">
                Tvorba testov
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
