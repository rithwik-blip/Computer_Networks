# Design and Implementation of a Scalable Campus Internetwork with Dual-Stack IPv4/IPv6 Dynamic Routing and DSCP-Based Traffic Prioritization

## Abstract
Modern campus networks require high availability, seamless dual-stack IPv4/IPv6 connectivity, hierarchical scalability, and deterministic Quality of Service (QoS) for latency-sensitive applications. This project presents the design, configuration, and validation plan for a scalable two-building campus internetwork implemented using Cisco IOS/IOS XE devices. The architecture employs a redundant core layer (`CORE-1` as the preferred path with an OSPF cost of 10 per link, and `CORE-2` as the backup path with a cost of 30 per link) connecting two distribution routers (`DIST-A` and `DIST-B`) acting as Area Border Routers (ABRs). Dual-stack dynamic routing is achieved using OSPFv2 for IPv4 and OSPFv3 for IPv6, with area-level route summarization (`10.10.0.0/16` and `2001:db8:7:a00::/56` for Area 10; `10.20.0.0/16` and `2001:db8:7:1400::/56` for Area 20) to minimize routing table size and isolate topology changes. At the access layer, `ACCESS-A` and `ACCESS-B` switches segment traffic into dedicated VLANs (`10 ADMIN`, `20 VOICE`, `30 STUDENTS`, `40 SERVERS`) over 802.1Q trunks. To guarantee application performance during congestion, a hierarchical Modular QoS CLI (MQC) policy shapes backbone egress traffic to 10 Mb/s, providing strict-priority Low Latency Queueing (LLQ) for voice (`EF`, 20% / 2 Mb/s) and guaranteed bandwidth for video (`AF41`, 30% / 3 Mb/s) alongside best-effort default traffic.

## Introduction
As enterprise and university campuses expand, network infrastructures must support growing user density, diverse traffic types (voice, video, and data), and the transition to IPv6 without compromising reliability. Flat network designs suffer from broadcast storms, large routing tables, and single points of failure.

To address these challenges, this project implements a hierarchical three-tier campus internetwork:
- **Core Layer (`CORE-1`, `CORE-2`):** Provides high-speed, redundant backbone transport in OSPF Area 0. Asymmetric OSPF link costs ensure deterministic primary/backup path selection.
- **Distribution Layer (`DIST-A`, `DIST-B`):** Acts as the boundary between the backbone (Area 0) and building-specific areas (Area 10 and Area 20). These routers perform inter-VLAN routing, ABR route summarization, and backbone QoS enforcement.
- **Access Layer (`ACCESS-A`, `ACCESS-B`):** Connects end hosts (`A1`, `A2`, `B1`, `B2`) via untagged access ports assigned to departmental and functional VLANs, trunked to the distribution layer via IEEE 802.1Q.

By combining dual-stack OSPFv2/OSPFv3 with DSCP-based hierarchical QoS, the network ensures uninterrupted connectivity during link failures and protects real-time voice and video streams under heavy congestion.

## Project Outcomes
Upon completing the configuration and acceptance testing defined in `README.md` and `LAB.md`, the project achieves the following outcomes:
1. **Automated Configuration & Verification:** `campus.py` validates the addressing plan, modeled paths, and generates/verifies the IOS/IOS XE configuration files in `configs/`.
2. **Layer 2 Segmentation:** Access switches (`ACCESS-A`, `ACCESS-B`) isolate host traffic into dedicated VLANs (`10`, `20`, `30`, `40`) and carry them over 802.1Q trunks to the distribution routers.
3. **Dual-Stack Dynamic Routing:** Every router establishes two `FULL` OSPF neighbors in both OSPFv2 (IPv4) and OSPFv3 (IPv6) across Area 0 point-to-point backbone links, with passive interfaces enabled on access-facing subnets.
4. **Hierarchical Route Summarization:** `DIST-A` and `DIST-B` advertise concise inter-area summary routes (`10.10.0.0/16` & `2001:db8:7:a00::/56` for Area 10; `10.20.0.0/16` & `2001:db8:7:1400::/56` for Area 20), enabling seamless addition of future VLANs or buildings.
5. **Resilient Failover & Recovery:** Traffic normally traverses `CORE-1` (total backbone cost 20). Upon failure of a primary link, both IPv4 and IPv6 traffic automatically reconverge onto `CORE-2` (total backbone cost 60) and return to `CORE-1` once restored.
6. **Congestion Management & QoS:** Under simulated 18 Mb/s offered load against the 10 Mb/s backbone shaper, `EF` (voice) and `AF41` (video) traffic receive prioritized forwarding and guaranteed bandwidth with minimal loss/jitter, while unclassified traffic continues forwarding in the default class.

## Model Diagram

```mermaid
flowchart TD
    subgraph Core["Backbone (OSPF Area 0)"]
        CORE1["CORE-1 (Preferred)<br/>Cost: 10 per link"]
        CORE2["CORE-2 (Backup)<br/>Cost: 30 per link"]
    end

    subgraph BldgA["Building A (OSPF Area 10)<br/>Summary: 10.10.0.0/16 | 2001:db8:7:a00::/56"]
        DISTA["DIST-A (ABR)"]
        ACCESSA["ACCESS-A (IOSvL2)"]
        A1["Host A1 (VLAN 10 ADMIN)<br/>10.10.1.10/24<br/>2001:db8:7:a01::10/64"]
        A2["Host A2 (VLAN 20 VOICE)<br/>10.10.2.10/24<br/>2001:db8:7:a02::10/64"]
    end

    subgraph BldgB["Building B (OSPF Area 20)<br/>Summary: 10.20.0.0/16 | 2001:db8:7:1400::/56"]
        DISTB["DIST-B (ABR)"]
        ACCESSB["ACCESS-B (IOSvL2)"]
        B1["Host B1 (VLAN 30 STUDENTS)<br/>10.20.1.10/24<br/>2001:db8:7:1401::10/64"]
        B2["Host B2 (VLAN 40 SERVERS)<br/>10.20.2.10/24<br/>2001:db8:7:1402::10/64"]
    end

    DISTA -- "Gi1 <-> Gi1<br/>10.255.0.0/30 | ::f001/64" --- CORE1
    CORE1 -- "Gi2 <-> Gi1<br/>10.255.0.4/30 | ::f002/64" --- DISTB
    DISTA -- "Gi2 <-> Gi1<br/>10.255.0.8/30 | ::f003/64" --- CORE2
    CORE2 -- "Gi2 <-> Gi2<br/>10.255.0.12/30 | ::f004/64" --- DISTB

    DISTA -- "Gi3 <-> Gi0/0 (802.1Q Trunk)" --- ACCESSA
    DISTB -- "Gi3 <-> Gi0/0 (802.1Q Trunk)" --- ACCESSB

    ACCESSA -- "Gi0/1" --- A1
    ACCESSA -- "Gi0/2" --- A2
    ACCESSB -- "Gi0/1" --- B1
    ACCESSB -- "Gi0/2" --- B2
```
