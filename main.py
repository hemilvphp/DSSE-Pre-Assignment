from pydriller import Repository
import os

list_of_issue_ids = [
    "JCLOUDS-27",
    "JCLOUDS-43",
    "JCLOUDS-276",
    "JCLOUDS-435",
    "JCLOUDS-1548",
]

Repo_Url = "https://github.com/apache/jclouds"


def main():
    unique_commits = set()
    unique_file_paths = set()
    total_dmm_sum = 0.0

    print(f"Analyzing repository: {Repo_Url}")
    print("This may take a moment as PyDriller scans the history...")

    for commit in Repository(Repo_Url).traverse_commits():
        if any(issue_id in commit.msg for issue_id in list_of_issue_ids):
            unique_commits.add(commit.hash)

            for modified_file in commit.modified_files:
                if modified_file.new_path:
                    unique_file_paths.add(modified_file.new_path)
                elif modified_file.old_path:
                    unique_file_paths.add(modified_file.old_path)

            commit_unit_size = 0
            commit_complexity = 0
            commit_interfacing = 0
            file_count = len(commit.modified_files)

            if file_count == 0:
                continue

            for m_file in commit.modified_files:

                commit_unit_size += m_file.nloc if m_file.nloc else 0

                commit_complexity += m_file.complexity if m_file.complexity else 0

                commit_interfacing += len(m_file.methods)

            avg_unit_size = commit_unit_size / file_count
            avg_complexity = commit_complexity / file_count
            avg_interfacing = commit_interfacing / file_count

            dmm_score_per_commit = (
                avg_unit_size + avg_complexity + avg_interfacing
            ) / 3
            total_dmm_sum += dmm_score_per_commit

    # Calculation
    total_commits = len(unique_commits)
    total_files = len(unique_file_paths)

    print("\n" + "=" * 30)
    print("PYDRILLER ANALYSIS RESULTS")
    print("=" * 30)

    if total_commits > 0:
        ratio = total_files / total_commits
        print(f"Total Unique Commits Found: {total_commits}")
        print(f"Total Unique File Paths:    {total_files}")
        print(f"Ratio (Files per Commit):   {ratio:.2f}")
    else:
        print("No commits found matching those Issue IDs.")

    total_commits_count = len(unique_commits)

    print("\n" + "=" * 35)
    print("DELTA MAINTAINABILITY RESULTS")
    print("=" * 35)

    if total_commits_count > 0:
        final_score = total_dmm_sum / total_commits_count
        print(f"Total Target Commits:  {total_commits_count}")
        print(f"Sum of DMM Scores:     {total_dmm_sum:.2f}")
        print(f"Final DMM Metric:      {final_score:.2f}")
    else:
        print("No matching commits found to calculate metrics.")

    print("Total commits analyzed : ", total_commits_count)
    print(f"Average number of files changed : {ratio:.2f}")
    print(f"Final DMM Metric:      {final_score:.2f}")


if __name__ == "__main__":
    main()
