"use client";

import React, { useState } from "react";
import { TestTube, Plus, Search, Filter } from "lucide-react";
import { Card, CardContent, CardHeader } from "../../../components/ui/Card";
import { Button } from "../../../components/ui/Button";
import { Input } from "../../../components/ui/Input";
import CreateTestForm from "../../../components/forms/CreateTestForm";
import { useTestBanks } from "../../../hooks/api";
import { LoadingSpinner } from "../../../components/LoadingSpinner";

export default function TestLibraryPage() {
  const { data: testBanks, isLoading, error } = useTestBanks();
  const [searchTerm, setSearchTerm] = useState("");
  const [showCreateForm, setShowCreateForm] = useState(false);

  const filteredTests =
    testBanks?.filter(
      (test) =>
        test.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
        test.subject.toLowerCase().includes(searchTerm.toLowerCase()),
    ) || [];

  if (isLoading) {
    return <LoadingSpinner />;
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Knižnica testov</h1>
          <p className="text-gray-600">Spravujte testy a otázky</p>
        </div>
        <Button
          leftIcon={<Plus className="w-4 h-4" />}
          onClick={() => setShowCreateForm(true)}
        >
          Vytvoriť nový test
        </Button>
      </div>

      {showCreateForm && (
        <CreateTestForm
          onSuccess={() => {
            setShowCreateForm(false);
          }}
          onCancel={() => setShowCreateForm(false)}
        />
      )}

      <Card>
        <CardHeader>
          <div className="flex items-center space-x-4">
            <div className="flex-1">
              <Input
                placeholder="Hľadať testy..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                leftIcon={<Search className="w-4 h-4" />}
              />
            </div>
            <Button variant="outline" leftIcon={<Filter className="w-4 h-4" />}>
              Filtrovať
            </Button>
          </div>
        </CardHeader>
        <CardContent>
          {error ? (
            <div className="text-center py-8">
              <p className="text-red-600">
                Error loading tests: {error.message}
              </p>
            </div>
          ) : filteredTests.length === 0 ? (
            <div className="text-center py-8">
              <TestTube className="w-12 h-12 text-gray-400 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-gray-900 mb-2">
                {searchTerm
                  ? "Žiadne testy nevyhovujú vyhľadávaniu"
                  : "Vytvorte svoj prvý test"}
              </h3>
              <p className="text-gray-600 mb-4">
                {searchTerm
                  ? "Skúste zmeniť vyhľadávací výraz"
                  : "Začnite vytvorením nového testu pre vašu organizáciu."}
              </p>
              <Button
                leftIcon={<Plus className="w-4 h-4" />}
                onClick={() => setShowCreateForm(true)}
              >
                Vytvoriť nový test
              </Button>
            </div>
          ) : (
            <div className="space-y-4">
              {filteredTests.map((test) => (
                <div
                  key={test.id}
                  className="border border-gray-200 rounded-lg p-4 hover:bg-gray-50"
                >
                  <div className="flex items-center justify-between">
                    <div className="flex-1">
                      <h3 className="text-lg font-medium text-gray-900">
                        {test.title}
                      </h3>
                      <p className="text-sm text-gray-600">{test.subject}</p>
                      <div className="flex items-center space-x-4 mt-2">
                        <span className="text-xs text-gray-500">
                          Version: {test.version}
                        </span>
                        <span
                          className={`text-xs px-2 py-1 rounded-full ${
                            test.status === "active"
                              ? "bg-green-100 text-green-800"
                              : test.status === "draft"
                                ? "bg-yellow-100 text-yellow-800"
                                : "bg-gray-100 text-gray-800"
                          }`}
                        >
                          {test.status}
                        </span>
                        <span className="text-xs text-gray-500">
                          Questions: N/A
                        </span>
                      </div>
                    </div>
                    <div className="flex items-center space-x-2">
                      <Button variant="outline" size="sm">
                        Edit
                      </Button>
                      <Button variant="outline" size="sm">
                        View
                      </Button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
