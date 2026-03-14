import os
from flask import Flask, render_template, request, redirect, url_for, flash
from datetime import datetime

from database import db, CityModel, CabModel, CabHistoryModel, BookingDemandModel

app = Flask(__name__)
app.config['SECRET_KEY'] = 'supersecretkey'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cabs.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    db.create_all()

@app.route('/')
def index():
    cts = CityModel.query.all()
    cbs = CabModel.query.all()
    dmd = BookingDemandModel.query.all()
    return render_template('index.html', cities=cts, cabs=cbs, demand_count=len(dmd))

@app.route('/onboard_city', methods=['POST'])
def onboard_city():
    cid = request.form.get('city_id')
    nm = request.form.get('name')
    if not cid or not nm:
        flash("City ID and Name are required.", "error")
        return redirect(url_for('index'))
        
    if CityModel.query.get(cid):
        flash("City already exists.", "error")
    else:
        c = CityModel(id=cid, name=nm)
        db.session.add(c)
        db.session.commit()
        flash(f"City {nm} onboarded successfully.", "success")
        
    return redirect(url_for('index'))

@app.route('/register_cab', methods=['POST'])
def register_cab():
    cid = request.form.get('cab_id')
    if not cid:
        flash("Cab ID is required.", "error")
        return redirect(url_for('index'))
        
    if CabModel.query.get(cid):
        flash("Cab already exists.", "error")
    else:
        n = datetime.utcnow()
        c = CabModel(id=cid, state="IDLE", city_id=None)
        h = CabHistoryModel(cab_id=cid, state="IDLE", city_id=None, start_time=n)
        db.session.add(c)
        db.session.add(h)
        db.session.commit()
        flash(f"Cab {cid} registered successfully.", "success")
        
    return redirect(url_for('index'))

@app.route('/book_cab', methods=['POST'])
def book_cab():
    cid = request.form.get('city_id')
    if not cid:
        flash("City ID is required to book a cab.", "error")
        return redirect(url_for('index'))
        
    n = datetime.utcnow()
    d = BookingDemandModel(city_id=cid, request_time=n)
    db.session.add(d)
    db.session.commit()
    
    ac = CabModel.query.filter_by(state="IDLE", city_id=cid).all()
    if not ac:
        flash("No cabs available right now in this city.", "error")
        return redirect(url_for('index'))
        
    def get_idl(c):
        l = CabHistoryModel.query.filter_by(cab_id=c.id, state="IDLE").order_by(CabHistoryModel.start_time.desc()).first()
        if l:
            return (n - l.start_time).total_seconds()
        return 0
        
    ac.sort(key=get_idl, reverse=True)
    sc = ac[0]
    
    lh = CabHistoryModel.query.filter_by(cab_id=sc.id).order_by(CabHistoryModel.start_time.desc()).first()
    if lh and not lh.end_time:
        lh.end_time = n
        
    sc.state = "ON_TRIP"
    sc.city_id = None
    nh = CabHistoryModel(cab_id=sc.id, state="ON_TRIP", city_id=None, start_time=n)
    db.session.add(nh)
    db.session.commit()
    
    flash(f"Success! Cab '{sc.id}' has been assigned to your booking.", "success")
    return redirect(url_for('index'))

@app.route('/change_state', methods=['POST'])
def change_state():
    cbid = request.form.get('cab_id')
    ns = request.form.get('state')
    cid = request.form.get('city_id')
    
    if not cbid or not ns:
        flash("Cab ID and State are required.", "error")
        return redirect(url_for('index'))
    
    c = CabModel.query.get(cbid)
    if not c:
        flash("Cab not found.", "error")
        return redirect(url_for('index'))
        
    if ns == "IDLE" and not cid:
        flash("When a cab becomes IDLE, it requires a City ID.", "error")
        return redirect(url_for('index'))
        
    n = datetime.utcnow()
    
    lh = CabHistoryModel.query.filter_by(cab_id=c.id).order_by(CabHistoryModel.start_time.desc()).first()
    if lh and not lh.end_time:
        lh.end_time = n
        
    c.state = ns
    if ns == "ON_TRIP":
        c.city_id = None
    else:
        c.city_id = cid
        
    nh = CabHistoryModel(cab_id=c.id, state=c.state, city_id=c.city_id, start_time=n)
    db.session.add(nh)
    db.session.commit()
    
    flash(f"State changed for {cbid} to {ns}.", "success")
    return redirect(url_for('index'))

@app.route('/analytics')
def analytics():
     cbid = request.args.get('cab_id')
     idl = 0
     if cbid:
         n = datetime.utcnow()
         hs = CabHistoryModel.query.filter_by(cab_id=cbid, state="IDLE").all()
         for h in hs:
             s = h.start_time
             e = h.end_time if h.end_time else n
             idl += (e - s).total_seconds()
             
     d = BookingDemandModel.query.all()
     dc = {}
     for x in d:
         dc[x.city_id] = dc.get(x.city_id, 0) + 1
     
     md = max(dc.values()) if dc else 0
     hdc = [c for c, count in dc.items() if count == md]
             
     cbs = CabModel.query.all()
     cts = CityModel.query.all()
     
     return render_template('analytics.html', 
                            cabs=cbs, cities=cts, 
                            idle_time_minutes=round(idl / 60, 2), 
                            selected_cab=cbid,
                            high_demand_cities=hdc,
                            max_demand=md)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
