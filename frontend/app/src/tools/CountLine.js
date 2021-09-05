import { Line } from './Line.js';
import { COLORS } from './../services/constants';

export class CountLine extends Line{
    constructor(p1,p2){
        super(p1,p2,COLORS.lightGreen);
    }
}