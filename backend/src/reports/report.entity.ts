import { Entity, PrimaryGeneratedColumn, Column, CreateDateColumn } from 'typeorm';

@Entity('reports')
export class ReportEntity {
  @PrimaryGeneratedColumn('uuid')
  id!: string;

  @Column()
  title!: string;

  @Column()
  type!: 'financial' | 'operational' | 'fleet' | 'system';

  @Column()
  generatedBy!: string;

  @Column('text')
  summary!: string;

  @CreateDateColumn()
  createdAt!: Date;
}
