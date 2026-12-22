extends SceneTree
func _initialize():
 run.call_deferred()
func run():
 var floor_body=StaticBody3D.new()
 var floor_shape=CollisionShape3D.new()
 floor_shape.shape=BoxShape3D.new()
 floor_shape.shape.size=Vector3(10,1,10)
 floor_body.add_child(floor_shape)
 root.add_child(floor_body)
 floor_body.position.y=-0.5
 var ball=RigidBody3D.new()
 var shape=CollisionShape3D.new()
 shape.shape=SphereShape3D.new()
 shape.shape.radius=0.5
 ball.add_child(shape)
 root.add_child(ball)
 ball.position.y=4
 for i in range(181):
  await physics_frame
  if i%60==0:print(i," y=",ball.position.y," vy=",ball.linear_velocity.y)
 print("contact_ok=",abs(ball.position.y-0.5)<0.015 and abs(ball.linear_velocity.y)<0.01)
 quit()
