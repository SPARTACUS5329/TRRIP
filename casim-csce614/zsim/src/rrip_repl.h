// Architecture HW 4 - R. Hambrick
#ifndef RRIP_REPL_H_
#define RRIP_REPL_H_

#include "repl_policies.h"

extern std::vector<uint64_t> gHotBBs;

// Static RRIP

/*
    On insertion into cache: RRPV = 2 for that block
    On hit: RRPV = 0
    On miss: check down array for RRPV's of 3; that's your victim. If none,
   increase all RRPV's and check again. Invalid blocks: RRPV = 3
*/

class SRRIPReplPolicy : public ReplPolicy {
protected:
  // add class member variables here
  uint32_t numLines;
  uint64_t rrpvMax;
  uint64_t *array;
  bool miss = false; // used to track if update() is from hit or miss
  // hits call update() only. misses call replaced() then update(), so this bool
  // can be used to track

public:
  // Constructor
  SRRIPReplPolicy(uint32_t _numLines, uint32_t _rrpvMax)
      : numLines(_numLines), rrpvMax(_rrpvMax) {
    array = new uint64_t[numLines];
    for (uint32_t i = 0; i < numLines; i++) {
      array[i] = rrpvMax; // All invalid initially
    }
  }

  // Destructor
  ~SRRIPReplPolicy() { delete[] array; }

  // add member methods here, refer to repl_policies.h
  // Working on update(), replaced(), and rank()

  // update() updated when a hit during CacheArray::lookup() or updated in miss
  // handling after replacement is done Need to differentiate newly inserted
  // block or old block
  void update(uint32_t id, const MemReq *req) {
    if (miss) {
      array[id] = rrpvMax - 1;
    } else {
      array[id] = 0;
    }
  }

  // replaced() replace the new line, may need to update some replacement info.
  void replaced(uint32_t id) {
    miss = true;
    array[id] = rrpvMax; // set to 3 since update() will set to 2 if needed
  }

  // rank() find a victim
  // find first rpv=3, if none, increment all
  template <typename C> inline uint32_t rank(const MemReq *req, C cands) {
    while (true) { // looping until we find a victim rrpv = 3

      for (auto ci = cands.begin(); ci != cands.end(); ci.inc()) {
        if (array[*ci] == rrpvMax) {
          // candidate found
          return *ci;
        }
      }
      // nothing found, increment all, then we re-check
      for (auto ci = cands.begin(); ci != cands.end(); ci.inc()) {
        array[*ci]++;
      }
    }
  }
  DECL_RANK_BINDINGS;
};

class TRRIPReplPolicy : public ReplPolicy {
protected:
  // add class member variables here
  uint32_t numLines;
  uint64_t rrpvMax;
  uint64_t *array;
  bool miss = false; // used to track if update() is from hit or miss
  // hits call update() only. misses call replaced() then update(), so this bool
  // can be used to track

public:
  // Constructor
  TRRIPReplPolicy(uint32_t _numLines, uint32_t _rrpvMax)
      : numLines(_numLines), rrpvMax(_rrpvMax) {
    array = new uint64_t[numLines];
    for (uint32_t i = 0; i < numLines; i++) {
      array[i] = rrpvMax; // All invalid initially
    }
  }

  // Destructor
  ~TRRIPReplPolicy() { delete[] array; }

  // add member methods here, refer to repl_policies.h
  // Working on update(), replaced(), and rank()

  // update() updated when a hit during CacheArray::lookup() or updated in miss
  // handling after replacement is done Need to differentiate newly inserted
  // block or old block
  void update(uint32_t id, const MemReq *req) {
    bool isHot = std::find(gHotBBs.begin(), gHotBBs.end(), req->lineAddr) !=
                 gHotBBs.end();
    if (miss) {
      array[id] = isHot ? 0 : rrpvMax - 1;
    } else {
      array[id] = isHot ? 0 : array[id] - 1;
    }
  }

  // replaced() replace the new line, may need to update some replacement info.
  void replaced(uint32_t id) {
    miss = true;
    array[id] = rrpvMax; // set to 3 since update() will set to 2 if needed
  }

  // rank() find a victim
  // find first rpv=3, if none, increment all
  template <typename C> inline uint32_t rank(const MemReq *req, C cands) {
    while (true) { // looping until we find a victim rrpv = 3

      for (auto ci = cands.begin(); ci != cands.end(); ci.inc()) {
        if (array[*ci] == rrpvMax) {
          // candidate found
          return *ci;
        }
      }
      // nothing found, increment all, then we re-check
      for (auto ci = cands.begin(); ci != cands.end(); ci.inc()) {
        array[*ci]++;
      }
    }
  }
  DECL_RANK_BINDINGS;
};

#endif // RRIP_REPL_H_
