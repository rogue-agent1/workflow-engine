#!/usr/bin/env python3
"""Workflow Engine - Define and execute multi-step workflows with conditions."""
import sys, time

class State:
    def __init__(self, name, on_enter=None, on_exit=None):
        self.name = name; self.on_enter = on_enter; self.on_exit = on_exit
        self.transitions = {}
    def add_transition(self, event, target, guard=None, action=None):
        self.transitions[event] = {"target": target, "guard": guard, "action": action}

class Workflow:
    def __init__(self, name):
        self.name = name; self.states = {}; self.current = None; self.history = []
    def add_state(self, state):
        self.states[state.name] = state
        if not self.current: self.current = state.name
    def trigger(self, event, ctx=None):
        state = self.states.get(self.current)
        if not state: return False
        trans = state.transitions.get(event)
        if not trans: return False
        if trans["guard"] and not trans["guard"](ctx or {}): return False
        if state.on_exit: state.on_exit(ctx or {})
        self.history.append({"from": self.current, "event": event, "to": trans["target"], "ts": time.time()})
        if trans["action"]: trans["action"](ctx or {})
        self.current = trans["target"]
        new_state = self.states.get(self.current)
        if new_state and new_state.on_enter: new_state.on_enter(ctx or {})
        return True

def main():
    wf = Workflow("OrderProcess")
    draft = State("draft", on_enter=lambda c: print("    Entered draft"))
    review = State("review", on_enter=lambda c: print("    Entered review"))
    approved = State("approved", on_enter=lambda c: print("    Entered approved"))
    rejected = State("rejected", on_enter=lambda c: print("    Entered rejected"))
    completed = State("completed", on_enter=lambda c: print("    Order completed!"))
    draft.add_transition("submit", "review")
    review.add_transition("approve", "approved", guard=lambda c: c.get("role") == "manager")
    review.add_transition("reject", "rejected")
    approved.add_transition("complete", "completed")
    rejected.add_transition("resubmit", "draft")
    for s in [draft, review, approved, rejected, completed]: wf.add_state(s)
    print("=== Workflow Engine ===\n")
    print(f"State: {wf.current}")
    for event, ctx in [("submit", {}), ("approve", {"role": "employee"}), ("approve", {"role": "manager"}), ("complete", {})]:
        ok = wf.trigger(event, ctx)
        role = ctx.get("role", "")
        print(f"  {event}({role}): {'OK' if ok else 'DENIED'} -> {wf.current}")
    print(f"\nHistory: {len(wf.history)} transitions")
    for h in wf.history:
        print(f"  {h['from']} --{h['event']}--> {h['to']}")

if __name__ == "__main__":
    main()
