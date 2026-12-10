import React, { useState } from 'react';
import { addCategory, addCourse, deleteCategory, deleteCourse, getCategories, getCourses, updateCategory, updateCourse } from '../../api/client';
import { categoryLabel, errorKey } from '../../locales/messages';
import { useRequest } from '../materials/useRequest';

function AddForm({ fields, submitLabel, send, onAdded, t }) {
  const [message, setMessage] = useState(null);
  const [busy, setBusy] = useState(false);
  async function submit(event) {
    event.preventDefault();
    const form = event.currentTarget;
    const values = Object.fromEntries(new FormData(form));
    setMessage(null);
    if (Object.values(values).some(value => !value.trim())) return setMessage({ error: 'required' });
    setBusy(true);
    try { await send(values); form.reset(); setMessage({ done: true }); onAdded(); }
    catch (err) { setMessage({ error: errorKey(err, 'taxonomy') }); }
    finally { setBusy(false); }
  }
  return <form className="admin-add-form" onSubmit={submit} noValidate>
    {fields.map(field => <label key={field.name}>{t(field.label)}<input name={field.name} maxLength={field.maxLength} disabled={busy}/></label>)}
    {message?.error && <p role="alert">{t(message.error)}</p>}{message?.done && <p role="status">{t('admin.added')}</p>}
    <button className="primary" disabled={busy}>{t(submitLabel)}</button>
  </form>;
}

// One row of the category or course table: Update (inline edit) and Delete (with a confirm click).
function EditableRow({ item, fields, display, save, remove, onChanged, t }) {
  const [mode, setMode] = useState('view');
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState(null);
  async function run(action, context, done) {
    setBusy(true); setMessage(null);
    try { await action(); setMode('view'); setMessage({ done }); onChanged(); }
    catch (err) { if (context === 'taxonomyDelete') setMode('view'); setMessage({ error: errorKey(err, context) }); }
    finally { setBusy(false); }
  }
  function submit(event) {
    event.preventDefault();
    const values = Object.fromEntries(new FormData(event.currentTarget));
    if (Object.values(values).some(value => !value.trim())) return setMessage({ error: 'required' });
    const changed = Object.fromEntries(Object.entries(values).filter(([name, value]) => value.trim() !== item[name]));
    if (Object.keys(changed).length === 0) return setMode('view');
    run(() => save(changed), 'taxonomy', 'admin.saved');
  }
  const formId = `edit-${fields[0].name}-${item[fields[0].idKey]}`;
  return <tr>
    {fields.map(field => <td key={field.name}>{mode === 'edit'
      ? <input form={formId} name={field.name} defaultValue={item[field.name]} maxLength={field.maxLength} aria-label={t(field.label)} disabled={busy}/>
      : display(field.name, item[field.name])}</td>)}
    <td className="admin-row-actions">
      {mode === 'edit' && <form id={formId} onSubmit={submit} noValidate>
        <button className="primary" disabled={busy}>{t('admin.save')}</button>
        <button type="button" disabled={busy} onClick={() => { setMode('view'); setMessage(null); }}>{t('admin.cancel')}</button>
      </form>}
      {mode === 'view' && <>
        <button type="button" disabled={busy} onClick={() => { setMode('edit'); setMessage(null); }}>{t('admin.edit')}</button>
        <button type="button" className="danger-btn" disabled={busy} onClick={() => { setMode('confirm'); setMessage(null); }}>{t('admin.delete')}</button>
      </>}
      {mode === 'confirm' && <>
        <button type="button" className="danger-btn" disabled={busy} onClick={() => run(remove, 'taxonomyDelete', 'admin.deleted')}>{t('admin.confirmDelete')}</button>
        <button type="button" disabled={busy} onClick={() => setMode('view')}>{t('admin.cancel')}</button>
      </>}
      {message?.error && <p role="alert">{t(message.error)}</p>}{message?.done && <p role="status">{t(message.done)}</p>}
    </td>
  </tr>;
}

function TaxonomyTable({ id, title, request, fields, display, save, remove, onChanged, t }) {
  const items = request.data;
  return <div><h3 id={id}>{title}</h3>
    {request.status === 'error' ? <div role="alert"><p>{t(errorKey(request.error))}</p><button onClick={request.retry}>{t('retry')}</button></div>
      : items === undefined ? <p>{t('loading')}</p>
      : items.length === 0 ? <p>{t('admin.nothing')}</p>
      : <div className="admin-table" tabIndex={0}><table aria-labelledby={id} className="admin-taxonomy-table">
        <thead><tr>{fields.map(field => <th key={field.name} scope="col">{t(field.label)}</th>)}<th scope="col">{t('admin.actions')}</th></tr></thead>
        <tbody>{items.map(item => <EditableRow key={item[fields[0].idKey]} item={item} fields={fields} display={display} t={t}
          save={values => save(item[fields[0].idKey], values)} remove={() => remove(item[fields[0].idKey])} onChanged={onChanged}/>)}</tbody>
      </table></div>}
  </div>;
}

export default function TaxonomyForms({ token, onAdded, t }) {
  const categories = useRequest(signal => getCategories({ signal }), []);
  const courses = useRequest(signal => getCourses({ signal }), []);
  const changed = () => { categories.retry(); courses.retry(); onAdded(); };
  const categoryFields = [{ name: 'category_name', idKey: 'category_id', label: 'admin.categoryName', maxLength: 100 }];
  const courseFields = [{ name: 'course_name', idKey: 'course_id', label: 'admin.courseName', maxLength: 150 },
    { name: 'course_code', idKey: 'course_id', label: 'admin.courseCode', maxLength: 30 }];
  return <section className="admin-panel" aria-labelledby="admin-taxonomy"><h2 id="admin-taxonomy">{t('admin.taxonomy')}</h2>
    <div className="admin-columns">
      <AddForm t={t} onAdded={changed} submitLabel="admin.addCategory" send={values => addCategory(values, token)}
        fields={[{ name: 'category_name', label: 'admin.categoryName', maxLength: 100 }]}/>
      <AddForm t={t} onAdded={changed} submitLabel="admin.addCourse" send={values => addCourse(values, token)}
        fields={[{ name: 'course_name', label: 'admin.courseName', maxLength: 150 }, { name: 'course_code', label: 'admin.courseCode', maxLength: 30 }]}/>
    </div>
    <TaxonomyTable id="admin-category-list" title={t('admin.categoryList')} request={categories} fields={categoryFields} t={t} onChanged={changed}
      display={(_, value) => categoryLabel(value, t)} save={(id, values) => updateCategory(id, values, token)} remove={id => deleteCategory(id, token)}/>
    <TaxonomyTable id="admin-course-list" title={t('admin.courseList')} request={courses} fields={courseFields} t={t} onChanged={changed}
      display={(_, value) => value} save={(id, values) => updateCourse(id, values, token)} remove={id => deleteCourse(id, token)}/>
  </section>;
}
