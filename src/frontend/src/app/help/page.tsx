"use client";

import React from "react";
import { HelpCircle, BookOpen, MessageCircle, Mail } from "lucide-react";
import { Card, CardContent, CardHeader } from "../../components/ui/Card";
import { Button } from "../../components/ui/Button";

export default function HelpPage() {
  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Pomoc a podpora</h1>
          <p className="text-gray-600">Nájdite odpovede na vaše otázky</p>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <Card>
          <CardContent className="p-6 text-center">
            <BookOpen className="w-12 h-12 text-blue-500 mx-auto mb-4" />
            <h3 className="text-lg font-semibold mb-2">Dokumentácia</h3>
            <p className="text-gray-600 mb-4">
              Kompletný návod na používanie systému
            </p>
            <Button variant="outline" className="w-full">
              Otvoriť dokumentáciu
            </Button>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6 text-center">
            <MessageCircle className="w-12 h-12 text-green-500 mx-auto mb-4" />
            <h3 className="text-lg font-semibold mb-2">FAQ</h3>
            <p className="text-gray-600 mb-4">
              Často kladené otázky a odpovede
            </p>
            <Button variant="outline" className="w-full">
              Zobraziť FAQ
            </Button>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6 text-center">
            <Mail className="w-12 h-12 text-purple-500 mx-auto mb-4" />
            <h3 className="text-lg font-semibold mb-2">Kontakt</h3>
            <p className="text-gray-600 mb-4">Napíšte nám svoju otázku</p>
            <Button variant="outline" className="w-full">
              Kontaktovať podporu
            </Button>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardContent className="p-6">
          <div className="flex items-center justify-center h-64">
            <div className="text-center">
              <HelpCircle className="w-12 h-12 text-gray-400 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-gray-900 mb-2">
                Pomoc a podpora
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
