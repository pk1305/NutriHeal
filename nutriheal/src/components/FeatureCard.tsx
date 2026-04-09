import { motion } from "framer-motion";

type Props = {
  title: string;
  description: string;
  icon: any;
  delay?: number;
};

function FeatureCard({ title, description, icon: Icon, delay = 0 }: Props) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 30 }}
      whileInView={{ opacity: 1, y: 0 }}
      transition={{ delay }}
      className="p-6 bg-white/5 backdrop-blur-md rounded-2xl shadow-lg hover:scale-105 transition"
    >
      <Icon className="w-8 h-8 text-blue-400 mb-4" />
      <h3 className="text-xl font-semibold text-white">{title}</h3>
      <p className="text-gray-300 mt-2">{description}</p>
    </motion.div>
  );
}

export default FeatureCard;