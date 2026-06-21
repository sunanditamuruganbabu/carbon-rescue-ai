const DIET_OPTIONS = [
  { value: "meat_heavy", label: "Meat-heavy" },
  { value: "average", label: "Average / mixed" },
  { value: "vegetarian", label: "Vegetarian" },
  { value: "vegan", label: "Vegan" },
];

export const DEFAULT_FOOTPRINT_INPUT = {
  electricity_kwh_month: 300,
  car_km_week: 100,
  flights_per_year: 1,
  diet_type: "average",
};

// One entry per numeric field. Keeping the bounds/step/label data here
// (rather than repeated inline per-field) means the four near-identical
// inputs below are rendered by a single NumberField, instead of four
// copies of the same label/input markup.
const NUMBER_FIELDS = [
  {
    field: "electricity_kwh_month",
    idSuffix: "electricity",
    label: "Electricity use",
    unit: "kWh per month",
    min: 0,
    max: 10000,
    step: 10,
  },
  {
    field: "car_km_week",
    idSuffix: "car",
    label: "Car travel",
    unit: "km per week",
    min: 0,
    max: 5000,
    step: 5,
  },
  {
    field: "flights_per_year",
    idSuffix: "flights",
    label: "Flights",
    unit: "return trips per year",
    min: 0,
    max: 100,
    step: 1,
  },
];

const INPUT_CLASSNAME =
  "tabular mt-1.5 w-full rounded-sm border border-sage/40 bg-paper px-3 py-2 focus:border-moss";

/** A single labeled numeric input, shared by every field in NUMBER_FIELDS. */
function NumberField({ id, label, unit, min, max, step, value, onChange }) {
  return (
    <div>
      <label htmlFor={id} className="block text-sm font-medium text-ink">
        {label}
        {unit && <span className="font-normal text-sage"> — {unit}</span>}
      </label>
      <input
        id={id}
        type="number"
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(e) => onChange(Number(e.target.value))}
        className={INPUT_CLASSNAME}
      />
    </div>
  );
}

/**
 * Controlled form for the four footprint inputs. `idPrefix` keeps
 * label/input `id` pairs unique when two instances of this form are
 * rendered on the same page (e.g. baseline + adjusted in the simulator).
 */
export default function FootprintForm({ values, onChange, idPrefix = "f" }) {
  function set(field, value) {
    onChange({ ...values, [field]: value });
  }

  return (
    <fieldset className="flex flex-col gap-5">
      {NUMBER_FIELDS.map((f) => (
        <NumberField
          key={f.field}
          id={`${idPrefix}-${f.idSuffix}`}
          label={f.label}
          unit={f.unit}
          min={f.min}
          max={f.max}
          step={f.step}
          value={values[f.field]}
          onChange={(value) => set(f.field, value)}
        />
      ))}

      <div>
        <label htmlFor={`${idPrefix}-diet`} className="block text-sm font-medium text-ink">
          Diet pattern
        </label>
        <select
          id={`${idPrefix}-diet`}
          value={values.diet_type}
          onChange={(e) => set("diet_type", e.target.value)}
          className={INPUT_CLASSNAME}
        >
          {DIET_OPTIONS.map((opt) => (
            <option key={opt.value} value={opt.value}>
              {opt.label}
            </option>
          ))}
        </select>
      </div>
    </fieldset>
  );
}
