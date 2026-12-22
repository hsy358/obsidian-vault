const j=require('@jscad/modeling')
const ring=j.booleans.subtract(j.primitives.cylinder({radius:60,height:20,segments:96}),j.primitives.cylinder({radius:45,height:40,segments:96}))
console.log(j.measurements.measureVolume(ring))
