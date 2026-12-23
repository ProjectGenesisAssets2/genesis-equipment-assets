using System;
using System.Collections.Generic;

namespace PublicLab
{
    [Serializable]
    public sealed class UnitView
    {
        public int id, team, lane, x, z;
    }

    [Serializable]
    public sealed class LabFrame
    {
        public int version, turn, playersPerTeam;
        public UnitView[] units;

        public void Validate()
        {
            if (version != 1 || turn < 1 || (playersPerTeam != 1 && playersPerTeam != 3 && playersPerTeam != 5)
                || units == null || units.Length > 10000)
                throw new FormatException("Invalid public frame");
            var ids = new HashSet<int>();
            foreach (var u in units)
                if (u == null || u.id <= 0 || !ids.Add(u.id) || u.team < 0 || u.team > 1
                    || u.lane < 0 || u.lane > 2 || u.x < -2000 || u.x > 2000 || u.z < -2000 || u.z > 2000)
                    throw new FormatException("Invalid unit view");
        }
    }
}
