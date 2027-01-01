# Contributing to Visual Intelligence Lab Website

Thank you for your interest in contributing to the Visual Intelligence Lab website! This document provides guidelines for contributing to this project.

## How to Contribute

### Reporting Issues

If you find a bug or have a suggestion for improvement:

1. Check if the issue already exists in the GitHub Issues
2. If not, create a new issue with a clear title and description
3. Include steps to reproduce (for bugs) or detailed explanation (for features)

### Making Changes

1. **Fork the Repository**
   ```bash
   git clone https://github.com/VILab-Drexel/VILab.github.io.git
   cd VILab.github.io
   ```

2. **Create a Branch**
   ```bash
   git checkout -b feature/your-feature-name
   # or
   git checkout -b fix/your-bug-fix
   ```

3. **Make Your Changes**
   - Follow the existing code style
   - Test your changes locally
   - Ensure the website displays correctly on different screen sizes

4. **Test Locally**

   The site is built from `info.json` and `data/` into `_site/`. You only need Python 3.9 or later.

   ```bash
   python3 tools/build.py && python3 tools/check.py
   python3 -m http.server 8000 --directory _site
   ```

   Visit `http://localhost:8000` to see your changes. The same check runs before every deployment, and an error stops it.

5. **Commit Your Changes**
   ```bash
   git add .
   git commit -m "Brief description of your changes"
   ```

6. **Push to Your Fork**
   ```bash
   git push origin feature/your-feature-name
   ```

7. **Create a Pull Request**
   - Go to the original repository on GitHub
   - Click "New Pull Request"
   - Select your branch
   - Provide a clear description of your changes

## Content Updates

### Updating Lab Information

To update the lab information, news, team members, or publications, edit the `info.json` file:

- **Team Members**: Add to the appropriate section (`faculty`, `phd_students`, `research_interns`, `undergraduate_students`, `star_scholars`, `research_coops`, `former_members`). Spell names as the student does. Do not merge two entries unless you know they are the same person
- **Publications**: Add to the `publications` array (see "Adding a paper" below)
- **News**: Add to the `news` array (newest first)

### Adding a Paper

**A paper without a page on this site** needs only an entry in `publications` in `info.json`. Copy the title and authors from the paper itself, in the same order. Leave a link empty (`""`) if it does not exist. Give every paper all the keywords from `keyword_order` that its abstract supports: a face, gait, or person recognition paper is also `Biometrics`, and a 3D face paper is also `3D Human Digitization`. Use:

- `project`: a project page
- `publisher`: the ACM, Springer, or IEEE page of the paper
- `pdf`: a PDF file that anyone can open
- `arxiv`: the arXiv abstract page
- `code`: a public code repository
- `data`: a dataset page or DOI

**A paper with a page on this site** also needs a record:

1. Run `python3 tools/build.py --new my-paper`. This creates `project/my-paper/index.html` and `data/papers/my-paper.json`.
2. Fill in the record. Copy the title, authors, and full abstract word for word from the paper.
3. Add the method, results, and figures to `project/my-paper/index.html`. Leave the `<!-- build:... -->` blocks as they are.
4. Add `project/my-paper/og.jpg`, a 1200×630 picture for shared links.
5. Add the paper to `info.json` with `"project": "project/my-paper/"`.
6. Build and check.

The build then writes the authors with their links, the abstract, the BibTeX, the search title and description, the Google Scholar tags, the structured data, the link to the research pages, and the sitemap entry.

What to put in the record:

| Field | Value |
|---|---|
| `cite` | `preprint` until the published version is online, then `proceedings`. One page describes one version. |
| `date` | For a preprint, the first arXiv date. For a published paper, the publication date. Use only the year or month if the day is unknown. |
| `status` | Text shown on the page, such as `Accepted to CVPR 2027`. |
| `venue`, `doi`, `publisher_url` | Only with `proceedings`. Copy them from the publisher's page. |
| `topics` | Folder names of [the research pages](https://liufeng2915.github.io/research/), such as `biometrics-digital-identity`. |
| `pdf` | Only if we may host the file. See below. |
| `sources` | Links to the pages where you confirmed the title, authors, date, and venue. They are not shown on the site. |
| `updated` | The date you last changed the content of the page. It becomes the date in the sitemap. |

If you cannot confirm a value on the paper, arXiv, or the publisher's page, leave it out. Do not guess.

**Author links** come from `data/authors.json`. Add a home page only if the author confirmed it or you know it is theirs. Authors without one appear as plain text.

**PDF files.** Put a PDF next to the page only if its license allows it (for example CC BY on arXiv) or all authors agree and the publisher permits it. Never upload the publisher's PDF. It must be smaller than 5 MB. Then add to the record:

```json
"pdf": {
  "file": "paper.pdf",
  "version": "Author version, arXiv 2701.01234v1",
  "license": "CC BY 4.0",
  "license_url": "https://creativecommons.org/licenses/by/4.0/"
}
```

**When a preprint is published**, change `cite` to `proceedings`, add `venue`, `doi`, `publisher_url`, and the publication `date`, then change `badge`, `venue`, `type`, and `links` in `info.json`.

To test all outside links, run `python3 tools/check.py --links`. It takes a minute or two and does not contact Google Scholar.

### Adding Images

1. Place faculty photos in `assets/faculty/`
2. Place student photos in `assets/students/`
3. Use descriptive filenames (e.g., `firstname_lastname.jpg`)
4. Optimize images for web (recommended max width: 500px)
5. Update the corresponding entry in `info.json` with the image path

### Style Guidelines

- **HTML**: Use semantic HTML5 elements
- **CSS**: Follow the existing naming conventions
- **JavaScript**: Use modern ES6+ syntax
- **JSON**: Maintain proper indentation (2 spaces)

### Code Quality

- Ensure your code is clean and well-commented
- Remove any console.log statements before committing
- Verify that all links work correctly
- Test on multiple browsers (Chrome, Firefox, Safari)
- Ensure responsive design works on mobile devices

## Review Process

1. All pull requests will be reviewed by lab maintainers
2. You may be asked to make changes or improvements
3. Once approved, your changes will be merged
4. Changes are automatically deployed via GitHub Pages

## Questions?

If you have questions about contributing, please contact:

- Prof. Feng Liu: fl397@drexel.edu
- Open an issue on GitHub for technical questions

## Code of Conduct

- Be respectful and professional in all interactions
- Provide constructive feedback
- Focus on what is best for the community
- Show empathy towards other contributors

Thank you for contributing to the Visual Intelligence Lab website!
