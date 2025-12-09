// temperature_collector.h
#ifndef TEMPERATURE_COLLECTOR_H_
#define TEMPERATURE_COLLECTOR_H_

#include <unordered_map>
#include <fstream>
#include <string>
#include "g_std/g_string.h"  // zsim's string type
#include "log.h"              // For info() logging

class TemperatureCollector {
private:
    std::unordered_map<uint64_t, uint64_t> pcAccessCounts;
    g_string outputFile;
    bool enabled;
    uint64_t totalAccesses;

public:
    TemperatureCollector() : enabled(false), totalAccesses(0) {}
    
    void init(const char* path) {
        if (path && strlen(path) > 0) {
            outputFile = path;
            enabled = true;
            info("Temperature Collector initialized, output: %s", path);
        } else {
            enabled = false;
            info("Temperature Collector disabled (no output path)");
        }
    }
    
    void recordAccess(uint64_t pc) {
        if (!enabled || pc == 0) return;  // Skip invalid PCs
        pcAccessCounts[pc]++;
        totalAccesses++;
    }
    
    void dumpProfile() {
        if (!enabled) return;
        
        info("Dumping temperature profile...");
        info("  Total accesses: %lu", totalAccesses);
        info("  Unique PCs: %lu", pcAccessCounts.size());
        
        std::ofstream out(outputFile.c_str());
        if (!out.is_open()) {
            warn("Failed to open temperature profile output: %s", outputFile.c_str());
            return;
        }
        
        // Write header
        out << "# PC Temperature Profile\n";
        out << "# Format: PC(hex) AccessCount(dec)\n";
        out << "# Total Accesses: " << totalAccesses << "\n";
        out << "# Unique PCs: " << pcAccessCounts.size() << "\n";
        
        for (const auto& pair : pcAccessCounts) {
            out << "0x" << std::hex << pair.first << " " 
                << std::dec << pair.second << "\n";
        }
        
        out.close();
        info("Temperature profile written to %s", outputFile.c_str());
    }
    
    ~TemperatureCollector() {
        dumpProfile();
    }
};

// Global instance (declare extern here)
extern TemperatureCollector* g_tempCollector;

#endif  // TEMPERATURE_COLLECTOR_H_