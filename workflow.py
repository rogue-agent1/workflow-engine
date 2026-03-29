import argparse, json

class Step:
    def __init__(self, name, action, next_steps=None, condition=None):
        self.name = name; self.action = action
        self.next_steps = next_steps or []; self.condition = condition

class Workflow:
    def __init__(self, name):
        self.name = name; self.steps = {}; self.start = None
    def add_step(self, step):
        self.steps[step.name] = step
        if not self.start: self.start = step.name
    def run(self, context=None):
        if context is None: context = {}
        current = self.start
        log = []
        visited = set()
        while current and current not in visited:
            visited.add(current)
            step = self.steps[current]
            result = step.action(context)
            log.append({"step": current, "result": result})
            if step.condition:
                current = step.condition(context, result)
            elif step.next_steps:
                current = step.next_steps[0]
            else:
                current = None
        return log

def demo():
    wf = Workflow("Order Processing")
    wf.add_step(Step("validate", lambda ctx: ctx.get("valid", True), ["check_stock"]))
    wf.add_step(Step("check_stock", lambda ctx: ctx.get("in_stock", True),
        condition=lambda ctx, r: "charge" if r else "backorder"))
    wf.add_step(Step("charge", lambda ctx: f"Charged ${ctx.get('total', 0)}", ["ship"]))
    wf.add_step(Step("backorder", lambda ctx: "Added to backorder queue"))
    wf.add_step(Step("ship", lambda ctx: f"Shipped to {ctx.get('address', 'N/A')}", ["notify"]))
    wf.add_step(Step("notify", lambda ctx: "Email sent"))

    contexts = [
        {"valid": True, "in_stock": True, "total": 49.99, "address": "123 Main St"},
        {"valid": True, "in_stock": False, "total": 29.99},
    ]
    for ctx in contexts:
        print(f"Context: {ctx}")
        log = wf.run(ctx)
        for entry in log:
            print(f"  [{entry['step']}] {entry['result']}")
        print()

def main():
    p = argparse.ArgumentParser(description="Workflow engine")
    p.add_argument("--demo", action="store_true")
    args = p.parse_args()
    if args.demo: demo()
    else: p.print_help()

if __name__ == "__main__":
    main()
