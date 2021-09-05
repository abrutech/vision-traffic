import { Line } from './Line.js';
import { COLORS } from './../services/constants';

export class SpeedLine extends Line{
    constructor(p1,p2){
        super(p1,p2,COLORS.lightYellow);
        this.realPerpendicularDistance = 10;
    }

    setPerpendicularDistance = (d) =>{
        this.realPerpendicularDistance = parseFloat(d,10);
    }
}