"use client";

import React from "react";
import { FileCheck, Plus } from "lucide-react";
import { Card, CardContent } from "../../../components/ui/Card";
import { Button } from "../../../components/ui/Button";

export default function DocumentsPage() {
  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Dokumenty</h1>
          <p className="text-gray-600">Spravujte dokumenty a šablóny</p>
        </div>
        <Button leftIcon={<Plus className="w-4 h-4" />}>
          Vytvoriť dokument
        </Button>
      </div>

      <Card>
        <CardContent className="p-6">
          <div className="flex items-center justify-center h-64">
            <div className="text-center">
              <FileCheck className="w-12 h-12 text-gray-400 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-gray-900 mb-2">
                Dokumenty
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
