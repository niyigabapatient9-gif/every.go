import { Entity, PrimaryGeneratedColumn, Column } from 'typeorm';

@Entity('buses')
export class BusEntity {
  @PrimaryGeneratedColumn('uuid')
  id!: string;

  @Column({ unique: true })
  plateNumber!: string;

  @Column()
  model!: string;

  @Column('int')
  capacity!: number;

  @Column({ default: 'active' })
  status!: 'active' | 'maintenance' | 'idle';

  @Column('float', { nullable: true })
  batteryLevel?: number;
}
