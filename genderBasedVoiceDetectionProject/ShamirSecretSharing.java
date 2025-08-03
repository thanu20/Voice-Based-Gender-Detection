import java.util.*;
import org.json.JSONObject;

public class ShamirSecretSharing {

    // Convert a number from a given base to decimal (base 10)
    public static long baseToDecimal(String value, int base) {
        return Long.parseLong(value, base);
    }

    // Perform Lagrange interpolation to find the constant term c
    public static double lagrangeInterpolation(List<long[]> points) {
        double c = 0.0;

        for (int i = 0; i < points.size(); i++) {
            long xi = points.get(i)[0];
            long yi = points.get(i)[1];
            
            // Compute the Lagrange basis polynomial L_i(0) for x = 0
            double li = 1.0;
            for (int j = 0; j < points.size(); j++) {
                if (i != j) {
                    long xj = points.get(j)[0];
                    li *= (0 - xj) / (double) (xi - xj);  // Evaluate L_i(0)
                }
            }

            // Add to the constant term
            c += yi * li;
        }

        return c;
    }

    // Process input data and find the constant term c
    public static double findConstantTerm(JSONObject data) {
        // Read n and k
        JSONObject keys = data.getJSONObject("keys");
        int n = keys.getInt("n");
        int k = keys.getInt("k");

        // Collect the points as (x, y) tuples
        List<long[]> points = new ArrayList<>();
        for (int i = 1; i <= n; i++) {
            int x = i;
            JSONObject point = data.getJSONObject(String.valueOf(i));
            int base = point.getInt("base");
            String y = point.getString("value");
            
            // Convert y from the given base to decimal
            long yDecimal = baseToDecimal(y, base);
            points.add(new long[] {x, yDecimal});
        }

        // Use Lagrange interpolation to find the constant term c
        return lagrangeInterpolation(points.subList(0, k));  // Use only the first k points
    }

    public static void main(String[] args) {
        // Test case 1
        String testcase1 = """
            {
                "keys": {
                    "n": 4,
                    "k": 3
                },
                "1": {
                    "base": "10",
                    "value": "4"
                },
                "2": {
                    "base": "2",
                    "value": "111"
                },
                "3": {
                    "base": "10",
                    "value": "12"
                },
                "6": {
                    "base": "4",
                    "value": "213"
                }
            }
        """;

        // Test case 2
        String testcase2 = """
            {
                "keys": {
                    "n": 9,
                    "k": 6
                },
                "1": {
                    "base": "10",
                    "value": "28735619723837"
                },
                "2": {
                    "base": "16",
                    "value": "1A228867F0CA"
                },
                "3": {
                    "base": "12",
                    "value": "32811A4AA0B7B"
                },
                "4": {
                    "base": "11",
                    "value": "917978721331A"
                },
                "5": {
                    "base": "16",
                    "value": "1A22886782E1"
                },
                "6": {
                    "base": "10",
                    "value": "28735619654702"
                },
                "7": {
                    "base": "14",
                    "value": "71AB5070CC4B"
                },
                "8": {
                    "base": "9",
                    "value": "122662581541670"
                },
                "9": {
                    "base": "8",
                    "value": "642121030037605"
                }
            }
        """;

        // Parse the JSON strings
        JSONObject jsonTestcase1 = new JSONObject(testcase1);
        JSONObject jsonTestcase2 = new JSONObject(testcase2);

        // Find and print the constant term for both test cases
        System.out.println("Secret for testcase 1: " + findConstantTerm(jsonTestcase1));
        System.out.println("Secret for testcase 2: " + findConstantTerm(jsonTestcase2));
    }
}
