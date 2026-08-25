export type Health = {
  status: "healthy";
  service: string;
  version: string;
  environment: string;
};

export type PluginPermissions = {
  read: string[];
  write: string[];
};

export type Plugin = {
  plugin_id: string;
  name: string;
  version: string;
  description: string;
  permissions: PluginPermissions;
  capabilities: string[];
};

export type PluginList = {
  items: Plugin[];
  count: number;
};

export type Ec2Instance = {
  instance_id: string;
  name: string;
  state: string;
  instance_type: string;
  availability_zone: string;
  private_ip: string | null;
  public_ip: string | null;
  platform: string;
  launch_time: string;
  monitoring: string;
};

export type Ec2InstanceList = {
  items: Ec2Instance[];
  count: number;
  region: string;
};

export type ApiProblem = {
  code?: string;
  detail?: string;
};

