export const DR_STAGES = {
  0: {
    name: 'No Diabetic Retinopathy',
    risk: 'Low',
    colorClass: 'text-green-700',
    backgroundColor: 'bg-green-50',
    borderColor: 'border-green-200',
    description:
      'No signs of diabetic retinopathy detected. Continue regular eye exams and maintain good glycemic control.',
  },
  1: {
    name: 'Mild Non-Proliferative DR',
    risk: 'Low',
    colorClass: 'text-yellow-700',
    backgroundColor: 'bg-yellow-50',
    borderColor: 'border-yellow-200',
    description:
      'Mild retinopathy with microaneurysms. Regular monitoring recommended. Consult with an ophthalmologist.',
  },
  2: {
    name: 'Moderate Non-Proliferative DR',
    risk: 'Moderate',
    colorClass: 'text-yellow-700',
    backgroundColor: 'bg-yellow-50',
    borderColor: 'border-yellow-200',
    description:
      'Moderate retinopathy with more extensive microaneurysms and bleeding. Prompt ophthalmologic evaluation required.',
  },
  3: {
    name: 'Severe Non-Proliferative DR',
    risk: 'High',
    colorClass: 'text-red-700',
    backgroundColor: 'bg-red-50',
    borderColor: 'border-red-200',
    description:
      'Severe retinopathy with significant retinal changes. Immediate specialist consultation recommended.',
  },
  4: {
    name: 'Proliferative DR',
    risk: 'Critical',
    colorClass: 'text-red-900',
    backgroundColor: 'bg-red-50',
    borderColor: 'border-red-400',
    description:
      'Advanced proliferative retinopathy with new blood vessel growth. Urgent ophthalmologic treatment required.',
  },
}

export const getDRStageInfo = (stage) => {
  return DR_STAGES[stage] || DR_STAGES[0]
}
