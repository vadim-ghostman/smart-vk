"use client";

import React from "react";
import { Users, Search, Filter, Star } from "lucide-react";
import { Card, CardContent, CardHeader } from "../../../components/ui/Card";
import { Button } from "../../../components/ui/Button";
import { Input } from "../../../components/ui/Input";

export default function CandidatesPage() {
  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">
            Zoznam kandidátov
          </h1>
          <p className="text-gray-600">Spravujte kandidátov a ich hodnotenia</p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" leftIcon={<Filter className="w-4 h-4" />}>
            Filtre
          </Button>
          <Button variant="outline" leftIcon={<Search className="w-4 h-4" />}>
            Vyhľadať
          </Button>
        </div>
      </div>

      <Card>
        <CardContent className="p-6">
          <div className="flex items-center justify-center h-64">
            <div className="text-center">
              <Users className="w-12 h-12 text-gray-400 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-gray-900 mb-2">
                Zoznam kandidátov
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
