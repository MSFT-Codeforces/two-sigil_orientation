#include <algorithm>
#include <array>
#include <iostream>
#include <numeric>
#include <string>
#include <utility>
#include <vector>

using namespace std;

/**
 * @brief Disjoint Set Union for undirected connectivity (silent corridors).
 */
class DisjointSetUnion {
public:
    /**
     * @brief Constructs a DSU for nodes 1..nodeCount.
     *
     * @param nodeCount Number of nodes.
     */
    explicit DisjointSetUnion(int nodeCount) {
        initialize(nodeCount);
    }

    /**
     * @brief Initializes DSU arrays for nodes 1..nodeCount.
     *
     * @param nodeCount Number of nodes.
     */
    void initialize(int nodeCount) {
        parent.resize(nodeCount + 1);
        componentSize.assign(nodeCount + 1, 1);
        iota(parent.begin(), parent.end(), 0);
    }

    /**
     * @brief Finds the representative root of a node.
     *
     * @param nodeIndex Node index.
     * @return Root representative.
     */
    int findRoot(int nodeIndex) {
        int currentNode = nodeIndex;
        while (parent[currentNode] != currentNode) {
            currentNode = parent[currentNode];
        }
        int rootNode = currentNode;

        currentNode = nodeIndex;
        while (parent[currentNode] != currentNode) {
            int nextNode = parent[currentNode];
            parent[currentNode] = rootNode;
            currentNode = nextNode;
        }
        return rootNode;
    }

    /**
     * @brief Unites two sets containing firstNode and secondNode.
     *
     * @param firstNode First node.
     * @param secondNode Second node.
     */
    void unite(int firstNode, int secondNode) {
        int firstRoot = findRoot(firstNode);
        int secondRoot = findRoot(secondNode);
        if (firstRoot == secondRoot) {
            return;
        }
        if (componentSize[firstRoot] < componentSize[secondRoot]) {
            swap(firstRoot, secondRoot);
        }
        parent[secondRoot] = firstRoot;
        componentSize[firstRoot] += componentSize[secondRoot];
    }

private:
    vector<int> parent;
    vector<int> componentSize;
};

/**
 * @brief Parity DSU supporting constraints value(a) XOR value(b) = w and value(x) = v.
 *
 * Node indices are 0..nodeCount-1.
 */
class ParityDisjointSetUnion {
public:
    /**
     * @brief Constructs the parity DSU.
     *
     * @param nodeCount Number of nodes (variables).
     */
    explicit ParityDisjointSetUnion(int nodeCount) {
        initialize(nodeCount);
    }

    /**
     * @brief Initializes DSU arrays.
     *
     * @param nodeCount Number of nodes (variables).
     */
    void initialize(int nodeCount) {
        this->nodeCount = nodeCount;
        parent.resize(nodeCount);
        componentSize.assign(nodeCount, 1);
        xorToParent.assign(nodeCount, 0);
        rootFixedValue.assign(nodeCount, -1);
        iota(parent.begin(), parent.end(), 0);
        pathNodes.clear();
    }

    /**
     * @brief Finds the root of a node and the XOR from the node to that root.
     *
     * @param nodeIndex Node index.
     * @return Pair (rootIndex, xorToRoot) where xorToRoot = value(node) XOR value(root).
     */
    pair<int, int> findWithXor(int nodeIndex) {
        pathNodes.clear();

        int currentNode = nodeIndex;
        int xorAccumulator = 0;
        while (parent[currentNode] != currentNode) {
            pathNodes.push_back(currentNode);
            xorAccumulator ^= xorToParent[currentNode];
            currentNode = parent[currentNode];
        }

        int rootNode = currentNode;
        int xorNodeToRoot = xorAccumulator;

        int rollingXorToRoot = xorNodeToRoot;
        for (int pathNode : pathNodes) {
            int oldXorToParent = xorToParent[pathNode];
            parent[pathNode] = rootNode;
            xorToParent[pathNode] = rollingXorToRoot;
            rollingXorToRoot ^= oldXorToParent;
        }

        return {rootNode, xorNodeToRoot};
    }

    /**
     * @brief Enforces value(firstNode) XOR value(secondNode) = requiredXor.
     *
     * @param firstNode First variable node.
     * @param secondNode Second variable node.
     * @param requiredXor Required XOR value in {0,1}.
     * @return True if consistent; false if a contradiction is found.
     */
    bool addXorConstraint(int firstNode, int secondNode, int requiredXor) {
        auto [firstRoot, xorFirstToRoot] = findWithXor(firstNode);
        auto [secondRoot, xorSecondToRoot] = findWithXor(secondNode);

        if (firstRoot == secondRoot) {
            return ((xorFirstToRoot ^ xorSecondToRoot) == requiredXor);
        }

        if (componentSize[firstRoot] < componentSize[secondRoot]) {
            swap(firstRoot, secondRoot);
            swap(xorFirstToRoot, xorSecondToRoot);
        }

        parent[secondRoot] = firstRoot;
        xorToParent[secondRoot] = xorFirstToRoot ^ xorSecondToRoot ^ requiredXor;
        componentSize[firstRoot] += componentSize[secondRoot];

        if (rootFixedValue[secondRoot] != -1) {
            int impliedFirstRootValue = rootFixedValue[secondRoot] ^ xorToParent[secondRoot];
            if (rootFixedValue[firstRoot] == -1) {
                rootFixedValue[firstRoot] = impliedFirstRootValue;
            } else if (rootFixedValue[firstRoot] != impliedFirstRootValue) {
                return false;
            }
        }

        return true;
    }

    /**
     * @brief Enforces value(nodeIndex) = assignedValue.
     *
     * @param nodeIndex Variable node.
     * @param assignedValue Assigned value in {0,1}.
     * @return True if consistent; false if a contradiction is found.
     */
    bool addAssignment(int nodeIndex, int assignedValue) {
        auto [rootNode, xorNodeToRoot] = findWithXor(nodeIndex);
        int requiredRootValue = assignedValue ^ xorNodeToRoot;

        if (rootFixedValue[rootNode] == -1) {
            rootFixedValue[rootNode] = requiredRootValue;
            return true;
        }
        return rootFixedValue[rootNode] == requiredRootValue;
    }

    /**
     * @brief If the component of nodeIndex is unfixed, fixes it so that value(nodeIndex) becomes 0.
     *
     * @param nodeIndex Variable node.
     */
    void fixComponentToMakeNodeZeroIfFree(int nodeIndex) {
        auto [rootNode, xorNodeToRoot] = findWithXor(nodeIndex);
        if (rootFixedValue[rootNode] == -1) {
            rootFixedValue[rootNode] = xorNodeToRoot;
        }
    }

    /**
     * @brief Sets all still-unfixed roots to 0.
     */
    void finalizeAllFreeRootsAsZero() {
        for (int nodeIndex = 0; nodeIndex < nodeCount; nodeIndex++) {
            int rootNode = findWithXor(nodeIndex).first;
            if (rootFixedValue[rootNode] == -1) {
                rootFixedValue[rootNode] = 0;
            }
        }
    }

    /**
     * @brief Returns the concrete value of nodeIndex (requires roots to be fixed).
     *
     * @param nodeIndex Variable node.
     * @return Value in {0,1}.
     */
    int getValue(int nodeIndex) {
        auto [rootNode, xorNodeToRoot] = findWithXor(nodeIndex);
        return rootFixedValue[rootNode] ^ xorNodeToRoot;
    }

private:
    int nodeCount = 0;
    vector<int> parent;
    vector<int> componentSize;
    vector<int> xorToParent;
    vector<int> rootFixedValue;
    vector<int> pathNodes;
};

/**
 * @brief Reads the instance, checks feasibility, and outputs the lexicographically smallest valid orientation string.
 *
 * @return 0 on normal termination.
 */
int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int chamberCount = 0;
    int doorCount = 0;
    int silentCorridorCount = 0;
    int edictCount = 0;
    int pactCount = 0;
    int lockCount = 0;

    cin >> chamberCount >> doorCount >> silentCorridorCount >> edictCount >> pactCount >> lockCount;

    vector<int> doorFrom(doorCount + 1, 0);
    vector<int> doorTo(doorCount + 1, 0);
    vector<int> doorSigil(doorCount + 1, 0);

    vector<array<int, 2>> incidentDoorCountBySigil(chamberCount + 1, {0, 0});
    for (int doorIndex = 1; doorIndex <= doorCount; doorIndex++) {
        int fromChamber = 0;
        int toChamber = 0;
        int sigilValue = 0;
        cin >> fromChamber >> toChamber >> sigilValue;

        doorFrom[doorIndex] = fromChamber;
        doorTo[doorIndex] = toChamber;
        doorSigil[doorIndex] = sigilValue;

        incidentDoorCountBySigil[fromChamber][sigilValue]++;
        incidentDoorCountBySigil[toChamber][sigilValue]++;
    }

    DisjointSetUnion silentCorridorDsu(chamberCount);
    for (int corridorIndex = 0; corridorIndex < silentCorridorCount; corridorIndex++) {
        int firstChamber = 0;
        int secondChamber = 0;
        cin >> firstChamber >> secondChamber;
        silentCorridorDsu.unite(firstChamber, secondChamber);
    }

    vector<int> silentRootOfChamber(chamberCount + 1, 0);
    for (int chamberIndex = 1; chamberIndex <= chamberCount; chamberIndex++) {
        silentRootOfChamber[chamberIndex] = silentCorridorDsu.findRoot(chamberIndex);
    }

    vector<int> uniqueRoots;
    uniqueRoots.reserve(chamberCount);
    for (int chamberIndex = 1; chamberIndex <= chamberCount; chamberIndex++) {
        uniqueRoots.push_back(silentRootOfChamber[chamberIndex]);
    }
    sort(uniqueRoots.begin(), uniqueRoots.end());
    uniqueRoots.erase(unique(uniqueRoots.begin(), uniqueRoots.end()), uniqueRoots.end());

    vector<int> componentIdOfRoot(chamberCount + 1, -1);
    for (int componentIndex = 0; componentIndex < static_cast<int>(uniqueRoots.size()); componentIndex++) {
        componentIdOfRoot[uniqueRoots[componentIndex]] = componentIndex;
    }

    auto getComponentId = [&](int chamberIndex) -> int {
        return componentIdOfRoot[silentRootOfChamber[chamberIndex]];
    };

    int componentCount = static_cast<int>(uniqueRoots.size());

    auto getVariableIndex = [&](int componentId, int sigilValue) -> int {
        return componentId * 2 + sigilValue;
    };

    vector<int> componentOfDoorFrom(doorCount + 1, 0);
    vector<int> componentOfDoorTo(doorCount + 1, 0);
    for (int doorIndex = 1; doorIndex <= doorCount; doorIndex++) {
        componentOfDoorFrom[doorIndex] = getComponentId(doorFrom[doorIndex]);
        componentOfDoorTo[doorIndex] = getComponentId(doorTo[doorIndex]);

        if (componentOfDoorFrom[doorIndex] == componentOfDoorTo[doorIndex]) {
            cout << "NO\n";
            return 0;
        }
    }

    ParityDisjointSetUnion parityDsu(2 * componentCount);

    for (int doorIndex = 1; doorIndex <= doorCount; doorIndex++) {
        int sigilValue = doorSigil[doorIndex];
        int firstVariable = getVariableIndex(componentOfDoorFrom[doorIndex], sigilValue);
        int secondVariable = getVariableIndex(componentOfDoorTo[doorIndex], sigilValue);
        if (!parityDsu.addXorConstraint(firstVariable, secondVariable, 1)) {
            cout << "NO\n";
            return 0;
        }
    }

    for (int edictIndex = 0; edictIndex < edictCount; edictIndex++) {
        int chamberIndex = 0;
        int sigilValue = 0;
        int edictType = 0;
        cin >> chamberIndex >> sigilValue >> edictType;

        if (incidentDoorCountBySigil[chamberIndex][sigilValue] == 0) {
            continue;
        }

        int variableIndex = getVariableIndex(getComponentId(chamberIndex), sigilValue);
        if (!parityDsu.addAssignment(variableIndex, edictType)) {
            cout << "NO\n";
            return 0;
        }
    }

    for (int pactIndex = 0; pactIndex < pactCount; pactIndex++) {
        int firstChamber = 0;
        int firstSigil = 0;
        int secondChamber = 0;
        int secondSigil = 0;
        int requiredParity = 0;
        cin >> firstChamber >> firstSigil >> secondChamber >> secondSigil >> requiredParity;

        int firstVariable = getVariableIndex(getComponentId(firstChamber), firstSigil);
        int secondVariable = getVariableIndex(getComponentId(secondChamber), secondSigil);

        if (firstVariable == secondVariable) {
            if (requiredParity == 1) {
                cout << "NO\n";
                return 0;
            }
            continue;
        }

        if (!parityDsu.addXorConstraint(firstVariable, secondVariable, requiredParity)) {
            cout << "NO\n";
            return 0;
        }
    }

    for (int lockIndex = 0; lockIndex < lockCount; lockIndex++) {
        int doorIndex = 0;
        int lockedBit = 0;
        cin >> doorIndex >> lockedBit;

        int sigilValue = doorSigil[doorIndex];
        int variableIndex = getVariableIndex(componentOfDoorFrom[doorIndex], sigilValue);
        if (!parityDsu.addAssignment(variableIndex, lockedBit)) {
            cout << "NO\n";
            return 0;
        }
    }

    for (int doorIndex = 1; doorIndex <= doorCount; doorIndex++) {
        int sigilValue = doorSigil[doorIndex];
        int variableIndex = getVariableIndex(componentOfDoorFrom[doorIndex], sigilValue);
        parityDsu.fixComponentToMakeNodeZeroIfFree(variableIndex);
    }

    parityDsu.finalizeAllFreeRootsAsZero();

    string answerBits(static_cast<size_t>(doorCount), '0');
    for (int doorIndex = 1; doorIndex <= doorCount; doorIndex++) {
        int sigilValue = doorSigil[doorIndex];
        int variableIndex = getVariableIndex(componentOfDoorFrom[doorIndex], sigilValue);
        int bitValue = parityDsu.getValue(variableIndex);
        answerBits[static_cast<size_t>(doorIndex - 1)] = static_cast<char>('0' + bitValue);
    }

    cout << "YES\n" << answerBits << "\n";
    return 0;
}