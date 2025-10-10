"use client";

import React from "react";
import { Eye, CheckCircle, XCircle, Clock } from "lucide-react";
import { Card, CardContent, CardHeader } from "../../../components/ui/Card";
import { Button } from "../../../components/ui/Button";
import { Badge } from "../../../components/ui/Badge";

export default function ReviewBoardPage() {
  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Revízna rada</h1>
          <p className="text-gray-600">Kontrolujte a schvaľujte hodnotenia</p>
        </div>
        <Badge variant="warning" className="text-sm">
          <Clock className="w-3 h-3 mr-1" />2 na kontrolu
        </Badge>
      </div>

      <Card>
        <CardContent className="p-6">
          <div className="flex items-center justify-center h-64">
            <div className="text-center">
              <Eye className="w-12 h-12 text-gray-400 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-gray-900 mb-2">
                Revízna rada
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
